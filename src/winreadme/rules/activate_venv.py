"""source venv/bin/activate"""

from ..shell import split_words
from . import Match, Rule

ENDING = "/bin/activate"


def check(command):
    for segment in command.segments:
        words = split_words(segment)
        if len(words) != 2 or words[0] not in ("source", "."):
            continue
        path = words[1].strip("\"'")
        if path.endswith(ENDING):
            folder = path[: -len(ENDING)].replace("/", "\\")
            if any(mark in folder for mark in ("$", "`", '"')):
                yield Match(segment, note="Use the actual environment folder in PowerShell.")
                continue
            script = folder + r"\Scripts\Activate.ps1"
            if any(char.isspace() for char in folder):
                script = f'& "{script}"'
            yield Match(segment, script)


RULE = Rule(
    "activate-venv", "Python virtual environments are activated differently on Windows", check
)
