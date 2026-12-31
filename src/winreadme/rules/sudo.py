"""sudo command"""

from ..shell import Command, replace_commands, split_words
from . import Match, Rule, load_rules

NOTE = 'Open PowerShell with "Run as administrator" first'


def _fix(text, line):
    """Let the other rules fix the command behind sudo, and collect their advice."""
    notes = [NOTE]
    for rule in load_rules():
        if rule.id == RULE.id or rule.whole_command:
            continue
        for match in rule.check(Command(text=text, line=line)):
            if match.found == text and not match.suggestion:
                text = ""  # the advice is for all of it, also when it has a pipe by now
            else:
                text = replace_commands(text, {match.found: match.suggestion})
            if match.note:
                notes.append(match.note)
    return text, "\n".join(notes)


def check(command):
    for segment in command.segments:
        words = split_words(segment)
        if words[0] != "sudo" or len(words) < 2:
            continue
        # With options such as "-u web", the rest is not simply a command.
        if words[1].startswith("-"):
            yield Match(segment, note=NOTE)
            continue
        suggestion, note = _fix(" ".join(words[1:]), command.line)
        yield Match(segment, suggestion, note)


RULE = Rule("sudo", '"sudo" is missing or turned off on most Windows PCs', check)
