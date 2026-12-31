"""mkdir -p src/{api,web}"""

import re

from ..powershell import as_list
from ..shell import split_words
from . import Match, Rule

# A comma inside braces is bash brace expansion. "${NAME}" is a variable.
_BRACE = re.compile(r"(?<!\$)\{([^{}]+,[^{}]+)\}")


def _expand(word):
    """Expand one unquoted brace list, or return None when the word is quoted."""
    if word[:1] in "'\"":
        return [word]
    match = _BRACE.search(word)
    if not match:
        return [word]
    prefix, suffix = word[: match.start()], word[match.end() :]
    expanded = []
    for part in match.group(1).split(","):
        expanded.extend(_expand(prefix + part + suffix))
    return expanded


def check(command):
    for segment in command.segments:
        words = split_words(segment)
        if words[0] != "mkdir":
            continue
        flags = [word for word in words[1:] if word.startswith("-")]
        folders = [word for word in words[1:] if not word.startswith("-")]
        # Other flags, such as -m, take a value.
        if not folders or any(flag not in ("-p", "--parents") for flag in flags):
            continue
        expanded = []
        changed = False
        for folder in folders:
            parts = _expand(folder)
            if parts != [folder]:
                changed = True
            expanded.extend(parts)
        if changed:
            yield Match(segment, f"mkdir {as_list(expanded)}")


RULE = Rule("mkdir-braces", 'PowerShell doesn\'t expand "{a,b}" in a path', check)
