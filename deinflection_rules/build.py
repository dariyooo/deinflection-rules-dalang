import json
import os
import shutil
import subprocess
import tarfile
from pathlib import Path

from dalang_dict import GitHubRepo, build_index, fetch, package_dictionary

GITHUB_REPO = "dariyooo/deinflection-rules-dalang"
MODULE_DIR = Path(__file__).parent
YOMITAN_DIR = Path("tmp/yomitan")
# Committed: DaKanji reads `rules/japanese-transforms.json` and `tests/japanese-transforms.json` through its submodule
RULES_DIR = Path("rules")
TESTS_DIR = Path("tests")
TRANSFORMS_GLOB = "*-transforms.json"
# Rule types DaLang reads, it skips the others (regex rules Yomitan names `other`)
SUPPORTED_RULE_TYPES = {"suffix", "prefix", "wholeWord"}

# Locked to the latest commit changing the transforms or their tests in sources.lock.json,
# updated by the Update workflow
YOMITAN = GitHubRepo(
    "yomitan.tar.gz",
    repo="yomidevs/yomitan",
    branch="master",
    path="ext/js/language test/language",
    used_for="deinflection rules (ext/js/language/*/*-transforms.js) and their test cases (test/language)",
)


def extract_yomitan(archive: Path, target: Path) -> Path:
    """Extracts the Yomitan repo to `target` (without the archive's top folder)."""
    shutil.rmtree(target, ignore_errors=True)
    staging = target.with_name(target.name + ".extract")
    shutil.rmtree(staging, ignore_errors=True)
    with tarfile.open(archive) as tar:
        tar.extractall(staging, filter="data")
    (top,) = staging.iterdir()
    top.rename(target)
    staging.rmdir()
    return target


def run_converter(script: str, yomitan_dir: Path, out_dir: Path) -> None:
    """Runs one of the Node.js converters, which import Yomitan's JavaScript and write JSON files to `out_dir`."""
    for path in out_dir.glob(TRANSFORMS_GLOB):
        path.unlink()  # languages removed upstream disappear
    env = {**os.environ, "YOMITAN_DIR": str(yomitan_dir.resolve()), "OUT_DIR": str(out_dir.resolve())}
    subprocess.run(["node", str(MODULE_DIR / script)], env=env, check=True)


def mark_unsupported_rules(rules: dict) -> int:
    """Gives rules that lost their data in the conversion the type `other`, returns how many.

    Some languages write rules by hand as objects with a RegExp and a function, which JSON drops, so a `suffix` or
    `prefix` rule is left without `inflected` and `base`. DaLang skips `other` rules instead of reading `null`.
    """
    marked = 0
    for transform in rules["transforms"].values():
        for rule in transform["rules"]:
            if rule["type"] in SUPPORTED_RULE_TYPES and not (
                isinstance(rule.get("inflected"), str) and isinstance(rule.get("base"), str)
            ):
                rule["type"] = "other"
                marked += 1
    return marked


def fix_rules(rules_dir: Path) -> None:
    for path in sorted(rules_dir.glob(TRANSFORMS_GLOB)):
        rules = json.loads(path.read_text(encoding="utf-8"))
        if marked := mark_unsupported_rules(rules):
            # Same formatting as the converter's `JSON.stringify(rules, null, 2)`
            path.write_text(json.dumps(rules, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"{path.name}: {marked} rules without data marked as unsupported")


def package_language(path: Path) -> None:
    """Packages `{language}-transforms.json` as the dictionary `{language}-transforms.zip` of format
    `dakanji-deinflection-rules`."""
    name = path.stem
    language = json.loads(path.read_text(encoding="utf-8"))["language"]
    index = build_index(
        "Deinflection rules",
        GITHUB_REPO,
        name,
        author="Yomitan authors",
        url=f"https://github.com/{GITHUB_REPO}",
        description="Yomitan's deinflection rules as JSON for DaKanji",
        attribution="Derived from the language transforms of Yomitan (GPL-3.0), https://github.com/yomidevs/yomitan",
        sourceLanguage=language,
    )
    package_dictionary(name, index, {}, extra_files={path.name: path}, format="dakanji-deinflection-rules")


def main() -> None:
    yomitan_dir = extract_yomitan(fetch(YOMITAN), YOMITAN_DIR)
    run_converter("convert.js", yomitan_dir, RULES_DIR)
    run_converter("convert-tests.js", yomitan_dir, TESTS_DIR)
    fix_rules(RULES_DIR)

    for path in sorted(RULES_DIR.glob(TRANSFORMS_GLOB)):
        package_language(path)
