"""Offline checks: no key, no network. The fake key below is obviously not real."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import check_env  # noqa: E402
import first_call  # noqa: E402

FAKE = "test-only-not-a-real-key-0000000000"


def test_missing_and_placeholder():
    assert check_env.key_status(None)[0] is False
    assert check_env.key_status("sk-ant-XXXX")[0] is False


def test_quotes_or_spaces_flagged():
    assert check_env.key_status(' "' + FAKE + '"')[0] is False


def test_never_echoes_the_key(capsys, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("ANTHROPIC_API_KEY", FAKE)
    (tmp_path / ".gitignore").write_text(".env\n")
    for ok, msg in check_env.checks():
        print(msg)
    out = capsys.readouterr().out
    assert FAKE not in out and FAKE[-8:] not in out and "value hidden" in out


def test_gitignore(tmp_path):
    g = tmp_path / ".gitignore"
    g.write_text("__pycache__/\n")
    assert not check_env.gitignore_covers_env(g)
    g.write_text(".venv/\n.env\n")
    assert check_env.gitignore_covers_env(g)


def test_env_example_is_placeholder_only():
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    text = open(os.path.join(here, ".env.example")).read()
    assert "ANTHROPIC_API_KEY=sk-ant-XXXX" in text


def test_first_call_offline():
    text, msg = first_call.say_hello(first_call.make_client(fake=True))
    assert text.startswith("Hello") and msg.usage.output_tokens == 40
