"""Splitting shell examples into commands."""

from winreadme.markdown import parse_blocks
from winreadme.shell import read_commands, split_comment, split_operators, split_words


def commands(text):
    (block,) = parse_blocks(f"```bash\n{text}\n```")
    return [command.text for command in read_commands(block)]


def test_words_keep_quotes_together():
    assert split_words("""echo "a b" 'c d' e\\ f""") == ["echo", '"a b"', "'c d'", "e\\ f"]


def test_operators_ignore_quotes_and_brackets():
    assert split_operators("a && b | c; d") == (["a", "b", "c", "d"], ["&&", "|", ";"])
    assert split_operators("echo 'a && b' $(c | d)") == (["echo 'a && b' $(c | d)"], [])


def test_comments():
    assert split_comment("npm start  # don't stop") == ("npm start", "# don't stop")
    assert split_comment("open http://x/#top") == ("open http://x/#top", "")


def test_prompts_mark_the_commands():
    assert commands("$ npm start\nexport is running\n(venv) $ ls") == ["npm start", "ls"]


def test_arrow_prompts_mark_commands_and_ignore_output():
    for prompt in ("❯", "➜"):
        assert commands(
            f"{prompt} npm ci && npm start\ntouch output.txt\n{prompt} touch a.txt"
        ) == ["npm ci && npm start", "touch a.txt"]


def test_arrow_prompts_with_a_virtualenv_or_host():
    assert commands("(venv) ❯ ls\nuser@host:~➜ ls") == ["ls", "ls"]


def test_arrows_in_arguments_or_without_a_space_are_not_prompts():
    assert commands("echo '❯ ➜'\n➜file") == ["echo '❯ ➜'", "➜file"]


def test_user_host_prompts_mark_commands_and_ignore_output():
    assert commands(
        "user@host:~$ touch a.txt\nexport is running\n"
        "(venv) dev@work.example:~/project$ ls\noutput"
    ) == ["touch a.txt", "ls"]


def test_ssh_clone_url_is_not_a_prompt():
    assert commands("git clone git@github.com:owner/repo.git\ntouch a.txt") == [
        "git clone git@github.com:owner/repo.git", "touch a.txt"
    ]


def test_joins_continued_lines():
    assert commands("docker run \\\n  app\nls") == ["docker run app", "ls"]


def test_skips_heredoc_contents():
    assert commands("cat > .env <<EOF\nexport A=1\nEOF\nls") == ["cat > .env <<EOF", "ls"]


def test_skips_script_files():
    assert commands("#!/bin/bash\nexport A=1") == []


def test_keeps_multi_line_quotes_together():
    assert commands("curl -d '{\n  touch x\n}' url\nls") == ["curl -d '{\n  touch x\n}' url", "ls"]


def test_an_unclosed_quote_does_not_swallow_the_block():
    assert commands("echo don't\nls") == ["echo don't", "ls"]
