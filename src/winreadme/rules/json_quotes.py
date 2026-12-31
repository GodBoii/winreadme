"""curl.exe -d '{"name":"Ada"}' url"""

from ..powershell import OWN_COMMANDS, escape_json, read_assignment
from ..shell import split_words
from . import Match, Rule


def check(command):
    for segment in command.segments:
        name = split_words(segment)[0]
        # Other rules cover "curl" and setting a variable.
        if name.lower() in OWN_COMMANDS or name in ("curl", "export") or read_assignment(name):
            continue
        suggestion = escape_json(segment)
        if suggestion != segment:
            yield Match(segment, suggestion)


RULE = Rule(
    "json-quotes",
    "Windows PowerShell removes the double quotes from JSON before the program gets it",
    check,
)
