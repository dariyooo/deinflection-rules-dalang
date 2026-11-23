from deinflection_rules.build import mark_unsupported_rules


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
