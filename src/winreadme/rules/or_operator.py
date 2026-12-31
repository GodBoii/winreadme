"""first || second"""

from . import Match, Rule


def check(command):
    if "||" not in command.operators:
        return
    if "&&" in command.operators:
        yield Match(
            command.text,
            "",
            'Commands that mix "&&" and "||" are hard to translate safely',
        )
        return
    segments = command.segments
    only_or = (
        set(command.operators) == {"||"}
        and len(segments) == len(command.operators) + 1
    )
    if only_or:
        lines = [segments[0]]
        lines.extend(f"if (-not $?) {{ {part} }}" for part in segments[1:])
        yield Match(
            command.text,
            "\n".join(lines),
            "Run the next command only when the previous one fails",
        )
    else:
        yield Match(
            command.text,
            "",
            "Run the fallback inside if (-not $?) { ... }",
        )


RULE = Rule(
    "or-operator", '"||" doesn\'t work in Windows PowerShell 5.1', check, whole_command=True
)
