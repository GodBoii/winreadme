import pytest
from helpers import suggestions


@pytest.mark.parametrize(
    "command, expected",
    [
        ("mkdir -p src/{api,web}", "mkdir src/api, src/web"),
        ("mkdir src/{api,web}", "mkdir src/api, src/web"),
        ("mkdir -p src/{api,web}/lib", "mkdir src/api/lib, src/web/lib"),
    ],
)
def test_flags(command, expected):
    assert suggestions("mkdir-braces", command) == [expected]


@pytest.mark.parametrize(
    "command",
    [
        'mkdir -p "src/{api,web}"',
        "mkdir -p 'src/{api,web}'",
        "mkdir -p ${NAME}",
        "mkdir -p src/api",
        "mkdir -m 700 src/{api,web}",
    ],
)
def test_leaves_alone(command):
    assert suggestions("mkdir-braces", command) == []
