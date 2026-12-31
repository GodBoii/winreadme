import pytest
from helpers import findings, suggestions


@pytest.mark.parametrize(
    "command, expected",
    [
        ("npm test || echo failed", "npm test\nif (-not $?) { echo failed }"),
        (
            "a || b || c",
            "a\nif (-not $?) { b }\nif (-not $?) { c }",
        ),
        ("cat a | sort || echo failed", ""),
        ("a && b || c", ""),
        ("npm test ||", ""),
        ("|| echo failed", ""),
    ],
)
def test_flags(command, expected):
    assert suggestions("or-operator", command) == [expected]


@pytest.mark.parametrize(
    "command",
    [
        "npm test",
        'docker run app sh -c "npm test || echo failed"',
        "echo 'a || b'",
        "npm test && echo done",
    ],
)
def test_leaves_alone(command):
    assert suggestions("or-operator", command) == []


def test_mixed_and_or_reports_only_or_with_note():
    found = findings("a && b || c")
    assert [f.rule_id for f in found] == ["or-operator"]
    assert found[0].suggestion == ""
    assert "&&" in found[0].note and "||" in found[0].note


def test_includes_fixes_from_other_rules():
    assert suggestions("or-operator", "touch a.txt || echo failed") == [
        "New-Item -ItemType File a.txt\nif (-not $?) { echo failed }"
    ]
    assert suggestions("or-operator", "npm test || touch failed.txt") == [
        "npm test\nif (-not $?) { New-Item -ItemType File failed.txt }"
    ]
