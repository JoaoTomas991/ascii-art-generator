"""Regression commands: each one broke once, or covers a main feature."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
RED = '\x1b[31m'
BLUE = '\x1b[34m'
CYAN = '\x1b[36m'


def is_braille(char: str) -> bool:
    return '\u2800' <= char <= '\u28ff'


# --- Shapes and colors ---

def test_rectangle(draw):
    assert draw('draw a rectangle 10x5').lines == ['#' * 10] * 5


def test_circle_in_blue(draw):
    out = draw('make a circle with radius 8 color blue')
    assert out.codes == [BLUE]
    assert len(out.lines) == 17
    assert out.lines == out.lines[::-1]


def test_heart(draw):
    lines = draw('draw a heart size 2').lines
    assert len(lines) == 11
    assert '    ' in lines[0].strip(), 'the two lobes should be apart'
    assert lines[-1].strip() == '##'


def test_spiral_has_gaps(draw):
    lines = [line for line in draw('make a spiral 20').lines if line]
    assert len(set(lines)) > 5
    assert any(' ' in line.strip() for line in lines)


def test_color_before_the_shape(draw):
    red = draw('draw a red heart')
    assert red.codes == [RED]
    assert red.lines == draw('draw a heart').lines


def test_color_list_cycles_per_line(draw):
    out = draw('make a rectangle 8x4 color red and blue')
    assert out.lines == ['#' * 8] * 4
    assert out.codes == [RED, BLUE, RED, BLUE]


def test_light_blue_is_a_color_not_a_border(draw):
    out = draw('draw a heart size 2 light blue')
    assert out.codes == [BLUE]
    assert out.lines == draw('draw a heart size 2').lines


# --- Styles ---

def test_dotted_fill(draw):
    out = draw('make a rectangle 8x4 with color cyan style dotted')
    assert out.codes == [CYAN]
    assert out.lines == ['# # # #', ' # # # #'] * 2


def test_shaded_keeps_the_size(draw):
    shaded = draw('draw a heart size 4 style shaded color red')
    plain = draw('draw a heart size 4')
    assert shaded.codes == [RED]
    assert any(is_braille(char) for char in shaded.text)
    assert len(shaded.lines) == len(plain.lines)
    assert max(map(len, shaded.lines)) == max(map(len, plain.lines))


def test_fill_and_border_together(draw):
    lines = draw('draw a heart size 2 dotted border double').lines
    assert set(lines[0]) == set(lines[-1]) == {'='}
    assert '# # #' in lines[1]


def test_bare_star_is_not_a_border_on_a_shape(draw):
    assert draw('draw a tree 6 with a star').lines == draw('draw a tree 6').lines


# --- Text, banners and boxes ---

def test_write(draw):
    pytest.importorskip('pyfiglet')
    assert draw('write HELLO').lines == [
        r' _  _ ___ _    _    ___',
        r'| || | __| |  | |  / _ \ '.rstrip(),
        r'| __ | _|| |__| |_| (_) |',
        r'|_||_|___|____|____\___/',
    ]


def test_banner_font_is_not_a_banner_box(draw):
    pytest.importorskip('pyfiglet')
    out = draw('write HELLO with font banner')
    assert 'ASCII' not in out.text
    assert out.lines[0] == '##     ## ######## ##       ##        #######'
    assert len(out.lines) == 7


def test_shadow_border_words_pick_the_shadow_font(draw):
    pytest.importorskip('pyfiglet')
    shadow = draw('write hello with shadow border').lines
    assert shadow == draw('write hello with font shadow').lines
    assert shadow != draw('write hello').lines


def test_banner_text(draw):
    text = draw('make a banner with text COOL').text
    assert 'COOL' in text
    assert 'ASCII' not in text


def test_box_text(draw):
    assert draw('create a box with text HI').lines == ['######', '# HI #', '######']


def test_border_word_stays_in_the_box_text(draw):
    assert 'FIRST LIGHT' in draw('box first light border fancy').text


# --- Emoji ---

def test_emoji_is_a_composed_face(draw):
    for _ in range(30):   # the face is random
        lines = draw('make an emoji').lines
        assert 9 <= len(lines) <= 14
        assert '.-"""""""-.' in '\n'.join(lines)


def test_sad_emoji_has_sad_brows(draw):
    for _ in range(30):
        text = draw('draw a sad emoji').text
        assert '__/' in text and '\\__' in text


# --- Compound commands ---

def test_compound_command_keeps_each_color(draw):
    out = draw('make a circle with radius 5 color blue and a rectangle 10x5 color red')
    first, second = out.raw.split('[2/2]')
    assert BLUE in first and RED not in first
    assert RED in second and BLUE not in second
    assert out.lines[-5:] == ['#' * 10] * 5


def test_three_shapes(draw):
    out = draw('draw a heart and a diamond and a star').text
    for number, shape in enumerate(('heart', 'diamond', 'star'), start=1):
        alone = draw(f'draw a {shape}').text.strip('\n')
        assert alone in out.split(f'[{number}/3]')[1]


# --- Taught words ---

def test_teach_persists(draw, learned_words_path):
    draw('teach ecstatic as happy')
    assert learned_words_path.exists()
    # Every draw() builds a new CLI, so this one reads the word from the file.
    assert draw('draw an ecstatic heart').codes == draw('draw a happy heart').codes != []


# --- The real entry point ---

def test_run_py_as_a_process(tmp_path):
    env = {**os.environ, 'HOME': str(tmp_path), 'USERPROFILE': str(tmp_path)}
    result = subprocess.run(
        [sys.executable, str(ROOT / 'run.py'), 'draw a rectangle 4x2 border rounded'],
        capture_output=True, encoding='utf-8', env=env, timeout=60,
    )
    assert result.returncode == 0, result.stderr
    assert '####' in result.stdout
    assert '\u256d' in result.stdout, 'UTF-8 output is broken when redirected'
