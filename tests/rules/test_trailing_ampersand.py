import pytest
from helpers import notes, suggestions


@pytest.mark.parametrize("command", ["npm start &", "npm start&"])
def test_flags(command):
    assert suggestions("trailing-ampersand", command) == [""]
    assert notes("trailing-ampersand", command) == ["Open a second window"]


@pytest.mark.parametrize(
    "command",
    [
        "npm install && npm start",
        "npm test 2>&1",
        'echo "npm start &"',
        "echo 'npm start &'",
        "npm start",
    ],
)
def test_leaves_alone(command):
    assert suggestions("trailing-ampersand", command) == []
    assert notes("trailing-ampersand", command) == []
