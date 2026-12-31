"""rm -rf folder"""

from ..powershell import as_list
from ..shell import split_words
from . import Match, Rule


def check(command):
    for segment in command.segments:
        words = split_words(segment)
        if words[0] != "rm":
            continue
        flags = {letter for w in words[1:] if w.startswith("-") and w[1:2] != "-" for letter in w[1:]}
        long_flags = {w[2:] for w in words[1:] if w.startswith("--")}
        targets = [word for word in words[1:] if not word.startswith("-")]
        # Plain "rm" and "rm -r" already work in PowerShell.
        if ("f" not in flags and "force" not in long_flags) or not targets:
            continue
        recurse = "-Recurse " if flags & {"r", "R"} or "recursive" in long_flags else ""
        yield Match(segment, f"Remove-Item {recurse}-Force {as_list(targets)}")


RULE = Rule("rm-force", 'PowerShell\'s "rm" doesn\'t understand "-rf" or "-f"', check)
