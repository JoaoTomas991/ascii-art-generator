"""Shared fixtures: run a command the way `python run.py "<command>"` does."""

import re

import pytest

import run
from ascii_art_generator import learned_words

ANSI = re.compile(r'\x1b\[[0-9;]*m')


class Output:
    """What a command printed, with and without its ANSI codes."""

    def __init__(self, raw: str):
        self.raw = raw
        self.text = ANSI.sub('', raw)
        # The drawing alone: no blank lines around it, no trailing spaces.
        self.lines = [line.rstrip() for line in self.text.strip('\n').split('\n')]

    @property
    def codes(self) -> list:
        """The ANSI codes in order, without the resets."""
        return [code for code in ANSI.findall(self.raw) if code != '\x1b[0m']


@pytest.fixture(autouse=True)
def learned_words_path(tmp_path, monkeypatch):
    """Keep every test away from the user's real learned_words.json."""
    path = tmp_path / 'config' / 'learned_words.json'
    monkeypatch.setattr(learned_words, 'LEARNED_WORDS_PATH', path)
    return path


@pytest.fixture
def draw(capsys):
    """Run one command in-process. An exception in it fails the test."""

    def _draw(command: str) -> Output:
        capsys.readouterr()
        run.run_command(command)
        return Output(capsys.readouterr().out)

    return _draw
