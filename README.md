# deinflection-rules-dalang

Yomitan's deinflection rules as JSON for DaKanji.

Yomitan defines its rules in JavaScript (`ext/js/language/*/*-transforms.js`).
The converters in `deinflection_rules/` import them with mocked helper functions and write plain JSON:
`{language}-transforms.json` with `language`, `conditions` and `transforms`, whose rules have `type`, `inflected`, `base`,
`conditionsIn` and `conditionsOut`.

* **Release assets**: one dictionary per language (format `dakanji-deinflection-rules`): `{language}-transforms.zip`
  with an `index.json` and the rule file as it is, plus its `.index.json` and `.manifest.json`.
  DaKanji downloads `japanese-transforms.zip` from the latest release.
* **Committed**: `rules/` and Yomitan's test cases in `tests/{language}-transforms.json`,
  DaKanji reads both through its submodule.
* **Unsupported rules**: rules Yomitan writes as regex with a function (`other`, and hand written rules that lose their
  data in JSON) are kept with the type `other`, the apps skip them.
* **Ukrainian** is missing: its rules require a minimum stem with a regex, which plain suffix rules cannot express, so
  it fails to convert.

## Sources

* [Yomitan](https://github.com/yomidevs/yomitan), locked in `sources.lock.json` to the latest commit changing
  `ext/js/language` or `test/language`.

## Installation

Make sure [uv](https://github.com/astral-sh/uv) is installed on your system and run

``` bash
uv sync
```

The build runs the converters with [Node.js](https://nodejs.org) 22 or newer.

## Usage

``` bash
uv run build.py
```

This writes `rules/` and `tests/` and packages every language into `out/` (`{language}-transforms.zip`, `.index.json`, `.manifest.json`).
Yomitan is extracted to `tmp/yomitan/`.

## Development

``` bash
uv run ruff check .          # lint
uv run ruff format .         # format
uv run pyright               # type check
uv run pytest                # tests
```

The repo follows the [DaLang dictionary repo standard](https://github.com/dariyooo/dalang-dict-utils/blob/main/docs/repo-standard.md),
update the shared setup with `uvx copier update --trust`.

## Release

Push a tag with today's date:

``` bash
git tag 2026-11-23 && git push origin 2026-11-23
```

The *Release* workflow runs the checks, builds with the tag as revision and publishes the GitHub release of the tag.
To redo a release, push the tag again with `git tag -f 2026-11-23 && git push -f origin 2026-11-23`.
The *Update* workflow checks the sources weekly and releases on its own if the output changed.

## License

Yomitan is licensed under the [GPL-3.0](https://github.com/yomidevs/yomitan/blob/master/LICENSE), the rules are derived from it.
