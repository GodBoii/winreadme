import pytest
from helpers import findings, suggestions


@pytest.mark.parametrize(
    "command, expected",
    [
        (
            """curl.exe -d '{"name":"Ada"}' http://localhost:3000""",
            r"""curl.exe -d '{\"name\":\"Ada\"}' http://localhost:3000""",
        ),
        ("""node send.js '["a", "b"]'""", r"""node send.js '[\"a\", \"b\"]'"""),
        (r"""node a.js '{"a":"say \"hi\""}'""", r"""node a.js '{ \"a\":\"say \\\"hi\\\"\"}'"""),
        ("""node a.js --data='{"a":1}'""", r"""node a.js --data='{\"a\":1}'"""),
        # A space between the quotes needs one outside of them.
        (
            """node a.js '{"name":"Ada Lovelace"}'""",
            r"""node a.js '{ \"name\":\"Ada Lovelace\"}'""",
        ),
        ("""node a.js '["a b"]'""", r"""node a.js '[ \"a b\"]'"""),
        (
            """node a.js '{"name": "Ada Lovelace"}'""",
            r"""node a.js '{\"name\": \"Ada Lovelace\"}'""",
        ),
        ("""rg '[^" ]' a.txt""", r"""rg '[^\" ]' a.txt"""),
    ],
)
def test_flags(command, expected):
    assert suggestions("json-quotes", command) == [expected]


@pytest.mark.parametrize(
    "command",
    [
        """echo '{"a":1}'""",
        "node a.js '{a: 1}'",
        r"""node a.js '{\"a\":1}'""",
        """node a.js "it's {'a': 1}" """,
        """git commit -m 'Say "hi"'""",
        """export DATA='{"a":1}'""",
        """DATA='{"a":1}'""",
    ],
)
def test_leaves_alone(command):
    assert suggestions("json-quotes", command) == []


def test_the_curl_suggestion_works_too():
    (report,) = findings("""curl -d '{"a":"b c"}' http://localhost:3000""")
    assert report.rule_id == "curl"
    assert report.suggestion == r"""curl.exe -d '{ \"a\":\"b c\"}' http://localhost:3000"""
