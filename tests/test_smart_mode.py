"""Stress test: the random generators always return a clean list of lines."""

import random

import pytest

from ascii_art_generator.smart_generator import smart_gen


@pytest.mark.parametrize('command', [
    'surprise me',
    'make something interesting',
    'create a geometric design',
    'generate a nature scene',
    'make something minimal',
    'create a complex pattern',
    'draw something abstract',
])
def test_smart_mode_returns_lines(command):
    for seed in range(100):   # fixed seeds, so a failure can be repeated
        random.seed(seed)
        art = smart_gen.generate_from_command(command)
        assert isinstance(art, list), f'seed {seed}: {type(art)}'
        assert all(isinstance(line, str) for line in art), f'seed {seed}'
        assert not any('\n' in line for line in art), f'seed {seed}'
