"""The command people run."""

import json

from winreadme.cli import main
from winreadme.rules import load_rules


def write(folder, name, text):
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_reports_problems(tmp_path, capsys):
    path = write(tmp_path, "README.md", "```bash\nexport KEY=abc\n```\n")
    assert main([str(path)]) == 1
    output = capsys.readouterr().out
    assert f"{path}:2  " in output
    assert "  Found: export KEY=abc\n" in output
    assert '  Try:   $env:KEY = "abc"\n' in output
    assert "Found 1 problem in 1 file." in output


def test_json_report(tmp_path, capsys):
    path = write(tmp_path, "指南.md", "```bash\ncd app && ls\n```\n")
    assert main(["--format", "json", str(path)]) == 1
    output = capsys.readouterr()
    assert output.err == ""
    assert json.loads(output.out) == [
        {
            "path": str(path),
            "line": 2,
            "rule_id": "and-operator",
            "message": '"&&" doesn\'t work in Windows PowerShell 5.1',
            "found": "cd app && ls",
            "suggestion": "cd app\nls",
            "note": "Run each command on its own line",
        }
    ]


def test_json_clean_file(tmp_path, capsys):
    path = write(tmp_path, "README.md", "```bash\nnpm start\n```\n")
    assert main(["--format", "json", str(path)]) == 0
    assert json.loads(capsys.readouterr().out) == []


def test_json_missing_path(tmp_path, capsys):
    assert main(["--format", "json", str(tmp_path / "missing.md")]) == 2
    output = capsys.readouterr()
    assert output.out == ""
    assert "can't find" in output.err


def test_lines_up_longer_suggestions(tmp_path, capsys):
    path = write(tmp_path, "README.md", "```bash\ncd app && ls\n```\n")
    main([str(path)])
    assert "  Try:   cd app\n         ls\n" in capsys.readouterr().out


def test_shows_advice_without_a_suggestion(tmp_path, capsys):
    path = write(tmp_path, "README.md", "```bash\nchmod +x run.sh\n```\n")
    main([str(path)])
    output = capsys.readouterr().out
    assert "  Note:  Skip this step" in output
    assert "Try:" not in output


def test_clean_file(tmp_path, capsys):
    path = write(tmp_path, "README.md", "```bash\nnpm start\n```\n")
    assert main([str(path)]) == 0
    assert "No Windows problems found in 1 file." in capsys.readouterr().out


def test_searches_folders_but_not_dependencies(tmp_path, capsys):
    write(tmp_path, "docs/guide.md", "```bash\ntouch a\n```\n")
    write(tmp_path, "node_modules/x/README.md", "```bash\ntouch b\n```\n")
    write(tmp_path, "notes.txt", "```bash\ntouch c\n```\n")
    assert main([str(tmp_path)]) == 1
    assert "Found 1 problem in 1 file." in capsys.readouterr().out


def test_searches_mdx_files_in_a_folder(tmp_path, capsys):
    write(tmp_path, "docs/guide.mdx", "```bash\ntouch a\n```\n")
    write(tmp_path, "docs/page.MDX", "```bash\nnpm start\n```\n")
    write(tmp_path, "notes.txt", "```bash\ntouch c\n```\n")
    assert main([str(tmp_path)]) == 1
    output = capsys.readouterr().out
    assert "guide.mdx:2" in output
    assert "Found 1 problem in 2 files." in output


def test_missing_path(tmp_path, capsys):
    assert main([str(tmp_path / "nope.md")]) == 2
    assert "can't find" in capsys.readouterr().err


def test_folder_without_markdown(tmp_path, capsys):
    assert main([str(tmp_path)]) == 2
    assert "no Markdown files" in capsys.readouterr().err


def test_list_rules(capsys):
    assert main(["--list-rules"]) == 0
    output = capsys.readouterr().out
    assert len(output.splitlines()) == len(load_rules()) >= 10


def test_rule_ids_are_unique():
    ids = [rule.id for rule in load_rules()]
    assert len(ids) == len(set(ids))
