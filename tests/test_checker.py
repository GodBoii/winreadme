"""Which blocks get checked, and which are left alone."""

import pytest
from helpers import findings
from winreadme.checker import check_text

EXPORT = "```bash\nexport KEY=abc\n```\n"


def count(text):
    return len(check_text(text))


@pytest.mark.parametrize("language", ["bash", "sh", "shell", "zsh", "console", ""])
def test_checks_shell_blocks(language):
    assert len(findings("export KEY=abc", language)) == 1


@pytest.mark.parametrize("language", ["python", "dockerfile", "yaml", "powershell"])
def test_skips_other_languages(language):
    assert findings("export KEY=abc", language) == []


def test_skips_unlabelled_block_that_is_not_shell():
    assert count("```\nif (a && b) { run(); }\n```\n") == 0
    assert count("```\nname = 1 && 2\n```\n") == 0


def test_skips_ordinary_sentences():
    assert count("Then run export KEY=abc and `export KEY=abc`.\n") == 0


@pytest.mark.parametrize(
    "label", ["## macOS", "## Linux / Mac", "On macOS and Linux:", "**Ubuntu**", "## Windows (WSL)"]
)
def test_skips_unix_sections(label):
    assert count(f"{label}\n\n{EXPORT}") == 0


@pytest.mark.parametrize("label", ["## Install", "On Linux, macOS and Windows:", "## Windows"])
def test_checks_sections_that_include_windows(label):
    assert count(f"{label}\n\n{EXPORT}") == 1


def test_unix_heading_ends_at_the_next_heading():
    assert count(f"## Linux\n\n{EXPORT}\n## Usage\n\n{EXPORT}") == 1


@pytest.mark.parametrize(
    "windows",
    [
        '```powershell\n$env:KEY = "abc"\n```\n',
        "On Windows:\n\n```\nset KEY=abc\n```\n",
        "### Windows\n\n```\nset KEY=abc\n```\n",
        "On Windows, use `set KEY=abc`.\n",
    ],
)
def test_quiet_when_a_windows_version_is_nearby(windows):
    assert count(f"## Install\n\n{EXPORT}\n{windows}") == 0


def test_windows_version_in_another_section_does_not_count():
    other = "## Other\n\n```powershell\ndir\n```\n"
    assert count(f"## Install\n\n{EXPORT}\n{other}") == 1


def test_comments_inside_a_block():
    assert findings("export KEY=abc  # on Windows: set KEY=abc") == []
    assert findings("export KEY=abc  # Linux only") == []
    assert findings("# macOS\nexport KEY=abc") == []
    assert len(findings("# macOS\nls\n\nexport KEY=abc")) == 1


def test_skips_linux_package_managers():
    assert findings("sudo apt update && sudo apt install git") == []
    assert findings("brew install git && brew upgrade") == []


def test_ignore_comment():
    assert count(f"<!-- winreadme: ignore -->\n{EXPORT}") == 0
    assert count(f"<!-- winreadme: ignore export -->\n{EXPORT}") == 0
    assert count(f"<!-- winreadme: ignore touch, sudo -->\n{EXPORT}") == 1
    assert count(f"{{/* winreadme: ignore */}}\n{EXPORT}") == 0
    assert count(f"{{/* winreadme: ignore export */}}\n{EXPORT}") == 0
    assert count(f"{{/* winreadme: ignore touch, sudo */}}\n{EXPORT}") == 1


def test_ignore_comment_covers_one_block():
    assert count(f"<!-- winreadme: ignore -->\n{EXPORT}\n{EXPORT}") == 1


def suggestion(command, rule_id):
    (result,) = [f.suggestion for f in findings(command) if f.rule_id == rule_id]
    return result


def test_suggestions_include_fixes_from_other_rules():
    assert (
        suggestion("python -m venv venv && source venv/bin/activate", "and-operator")
        == "python -m venv venv\nvenv\\Scripts\\Activate.ps1"
    )
    assert suggestion("chmod +x run.sh && npm start", "and-operator") == "npm start"
    assert (
        suggestion("PORT=1 npm start \\\n  --open", "line-continuation")
        == '$env:PORT = "1"\nnpm start --open'
    )


def test_one_report_when_a_continued_command_is_split():
    assert [f.rule_id for f in findings("npm ci && \\\n  npm start")] == ["and-operator"]


def test_reports_the_line_in_the_document():
    assert [f.line for f in check_text("# Title\n\n```bash\nls\nexport KEY=abc\n```\n")] == [5]
