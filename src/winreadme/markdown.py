"""Find the code blocks in a Markdown document, and the text around them."""

import re
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

_FENCE = re.compile(r"^\s*(?:[-*+]\s+|\d+[.)]\s+)?(`{3,}|~{3,})\s*(.*)$")
_HEADING = re.compile(r"^ {0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
_IGNORE = re.compile(
    r"(?:<!--\s*winreadme:\s*ignore\b([\w\s,-]*?)\s*-->"
    r"|\{\s*/\*\s*winreadme:\s*ignore\b([\w\s,-]*?)\s*\*/\s*\})",
    re.IGNORECASE,
)


@dataclass
class Block:
    """One fenced code block."""

    language: str
    # (line number in the document, text) for each line inside the block
    lines: List[Tuple[int, str]] = field(default_factory=list)
    # (line number, title) for each heading the block sits under, outermost first
    headings: Tuple[Tuple[int, str], ...] = ()
    # The closest text before and after the block, under the same heading
    lead_in: str = ""
    follow_up: str = ""
    # None: nothing ignored. Empty: every rule ignored. Otherwise: rule ids.
    ignored: Optional[frozenset] = None

    def ignores(self, rule_id: str) -> bool:
        return self.ignored is not None and (not self.ignored or rule_id in self.ignored)


def _language(info: str) -> str:
    """Read "bash" out of "bash", "bash title=x", "{.bash}" and "bash,ignore"."""
    match = re.match(r"\{?\s*\.?([\w+#-]+)", info)
    return match.group(1).lower() if match else ""


def parse_blocks(text: str) -> List[Block]:
    blocks: List[Block] = []
    headings: List[Tuple[int, int, str]] = []  # (level, line number, title)
    prose: List[str] = []  # text lines since the last heading or block
    block: Optional[Block] = None  # the block being read
    fence = ""
    waiting: Optional[Block] = None  # a finished block still missing its follow_up

    for number, line in enumerate(text.splitlines(), start=1):
        if block is not None:
            stripped = line.strip()
            if stripped.startswith(fence) and not stripped.strip(fence[0]):
                waiting, block = block, None
            else:
                block.lines.append((number, line))
            continue

        opening = _FENCE.match(line)
        # Text such as ```code``` on one line is not the start of a block.
        if opening and not (opening.group(1)[0] == "`" and "`" in opening.group(2)):
            ignored = None
            if prose:
                directive = _IGNORE.search(prose[-1])
                if directive:
                    names = directive.group(1) if directive.group(1) is not None else directive.group(2)
                    ignored = frozenset(re.findall(r"[\w-]+", names or ""))
                    prose.pop()
            fence = opening.group(1)
            block = Block(
                language=_language(opening.group(2)),
                headings=tuple((at, title) for _, at, title in headings),
                lead_in=prose[-1] if prose else "",
                ignored=ignored,
            )
            blocks.append(block)
            prose, waiting = [], None
            continue

        heading = _HEADING.match(line)
        if heading:
            level = len(heading.group(1))
            headings = [h for h in headings if h[0] < level]
            headings.append((level, number, heading.group(2)))
            prose, waiting = [], None
        elif line.strip():
            prose.append(line.strip())
            if waiting is not None:
                waiting.follow_up = line.strip()
                waiting = None

    return blocks
