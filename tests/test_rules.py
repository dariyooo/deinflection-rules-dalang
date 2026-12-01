import json
import zipfile

from deinflection_rules.build import mark_unsupported_rules, package_language


def _rules(*rules: dict) -> dict:
    return {"language": "ar", "conditions": {}, "transforms": {"t": {"name": "t", "rules": list(rules)}}}


def test_marks_rules_without_inflected_and_base_as_unsupported():
    rules = _rules(
        {"type": "prefix", "isInflected": {}, "conditionsIn": [], "conditionsOut": []},
        {"type": "suffix", "inflected": "ات", "base": "ة", "conditionsIn": [], "conditionsOut": []},
        {"type": "other", "isInflected": {}, "conditionsIn": [], "conditionsOut": []},
    )
    assert mark_unsupported_rules(rules) == 1
    assert [rule["type"] for rule in rules["transforms"]["t"]["rules"]] == ["other", "suffix", "other"]


def test_package_language_writes_a_rule_set_dictionary(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    path = tmp_path / "arabic-transforms.json"
    rules = {
        "language": "ar",
        "conditions": {"n": {"name": "n", "isDictionaryForm": True}},
        "transforms": {
            "t": {
                "name": "t",
                "rules": [
                    {"type": "suffix", "inflected": "ات", "base": "ة", "conditionsIn": ["n"], "conditionsOut": ["n"]}
                ],
            }
        },
    }
    path.write_text(json.dumps(rules), encoding="utf-8")

    package_language(path)

    with zipfile.ZipFile(tmp_path / "out" / "arabic-transforms.zip") as zipf:
        assert sorted(zipf.namelist()) == ["arabic-transforms.json", "index.json"]
        assert json.loads(zipf.read("arabic-transforms.json")) == rules
        index = json.loads(zipf.read("index.json"))
    assert (index["sourceLanguage"], index["minimumDaLangVersion"]) == ("ar", "4.0")
