"""npm start &"""

from ..shell import _scan
from . import Match, Rule


def check(command):
    text = command.text.rstrip()
    if not text.endswith("&") or text.endswith("&&"):
        return
    plain = {i for i, is_plain in _scan(text) if is_plain}
    if len(text) - 1 not in plain:
        return
    yield Match(text, note="Open a second window")


RULE = Rule(
    "trailing-ampersand",
    '"&" at the end of a command doesn\'t work in Windows PowerShell 5.1',
    check,
)
