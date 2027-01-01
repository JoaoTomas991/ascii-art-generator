"""Input the parser used to drop or ignore without a word."""

import pytest

import run
from ascii_art_generator.cli import ENCommandParser


def parse(command: str) -> dict:
    return ENCommandParser().parse_command(command)


def commands(command: str) -> list:
    parsed = parse(command)
    return [part['command'] for part in parsed.get('parts', [parsed])]


# --- "and" and commas inside a text ---

@pytest.mark.parametrize('command, text', [
    ('write hello, world', 'HELLO, WORLD'),
    ('write hello and world', 'HELLO AND WORLD'),
    ('write 1,000', '1,000'),
    ('write hello, my name is bob', 'HELLO, MY NAME IS BOB'),
    ('write copy and print', 'COPY AND PRINT'),
    ('write hello, color red', 'HELLO'),
    ('write hello and world with font slant', 'HELLO AND WORLD'),
    ('make a banner with text salt and pepper border double', 'SALT AND PEPPER'),
    ('box hello, world color blue', 'HELLO, WORLD'),
    ('box hello, with love', 'HELLO, WITH LOVE'),
    ('box hello, with border double', 'HELLO'),
    ('box hello, with dotted border', 'HELLO'),
    ('make a banner hello and width 30', 'HELLO'),
    ('write hello and , world', 'HELLO AND , WORLD'),
    # An article that is the text, not an introduction to it
    ('write a and b', 'A AND B'),
    ('write the and of', 'THE AND OF'),
    ('box a and b', 'A AND B'),
    ('make a banner with text A and B', 'A AND B'),
    ('write a house', 'HOUSE'),
    # No verb: a shape name later on is still text
    ('banner hello and my heart', 'HELLO AND MY HEART'),
    ('banner i love you, sweet heart', 'I LOVE YOU, SWEET HEART'),
    ('box hello with border star', 'HELLO'),
])
def test_text_keeps_its_separators(command, text):
    parsed = parse(command)
    assert parsed['command'] != 'compound'
    assert parsed['params']['text'] == text


@pytest.mark.parametrize('command, expected', [
    ('write HELLO and draw a heart', ['text_to_ascii', 'heart']),
    ('write HELLO and then draw a heart', ['text_to_ascii', 'heart']),
    ('write HELLO and a big red heart', ['text_to_ascii', 'heart']),
    ('write hello and, draw a heart', ['text_to_ascii', 'heart']),
    ('write hello and a small heart', ['text_to_ascii', 'heart']),
    ('write hello and a light blue heart', ['text_to_ascii', 'heart']),
    ('write hello and a bold star', ['text_to_ascii', 'star']),
    ('write hello and a 10x5 rectangle', ['text_to_ascii', 'rectangle']),
    ('write hello and a pattern', ['text_to_ascii', 'abstract']),
    ('write hello and a geometric pattern', ['text_to_ascii', 'geometric']),
    ('box hello and 10x5 rectangle', ['box', 'rectangle']),
    ('write hello, world and draw a heart and a star', ['text_to_ascii', 'heart', 'star']),
    ('draw a heart and write hello, world', ['heart', 'text_to_ascii']),
    ('make a banner and a heart', ['banner', 'heart']),
    ('draw a heart, a star and a diamond', ['heart', 'star', 'diamond']),
])
def test_a_new_command_still_splits(command, expected):
    assert commands(command) == expected


def test_comma_before_a_parameter_is_not_part_of_the_color():
    params = parse('draw a heart color red, style dotted')['params']
    assert (params['color'], params['fill']) == ('red', 'dotted')
    assert commands('box 10x5, color red') == ['rectangle']


# --- Fill before the shape ---

@pytest.mark.parametrize('before, after', [
    ('draw a dotted heart size 3', 'draw a heart size 3 style dotted'),
    ('draw a dotted red heart size 3', 'draw a heart size 3 color red style dotted'),
    ('draw a hollow rectangle 10x5', 'draw a rectangle 10x5 style hollow'),
    ('draw a shaded heart size 3', 'draw a heart size 3 style shaded'),
    ('draw a dotted heart size 3 style striped', 'draw a heart size 3 style striped'),
])
def test_fill_before_the_shape(draw, before, after):
    assert draw(before).raw == draw(after).raw


@pytest.mark.parametrize('command', [
    'draw a 10 x 5 rectangle', 'draw stars on a heart', 'draw dots in heart',
    'draw a dotted border heart', 'draw a dotted red border heart', 'draw border dotted heart',
    'draw a horizontal arrow', 'draw a vertical rectangle 4x8',
])
def test_words_that_are_not_a_fill(command):
    assert 'fill' not in parse(command)['params']


# --- Unknown colors ---

def test_unknown_color_is_reported_and_the_shape_still_drawn(draw):
    out = draw('draw a rectangle 4x2 color blurple')
    assert "Unknown color 'blurple'" in out.text
    assert out.lines[-2:] == ['####', '####']


def test_a_keyword_is_not_reported_as_a_color(draw):
    assert 'Unknown color' not in draw('draw a heart size 2 color with border double').text


@pytest.mark.parametrize('color', ['red', 'bright_red', 'light_blue', 'light blue', 'rainbow', 'red, blue'])
def test_known_colors_are_not_reported(draw, color):
    assert 'Unknown color' not in draw(f'draw a rectangle 4x2 color {color}').text


# --- Exit status ---

@pytest.mark.parametrize('command, status', [
    ('draw a heart', 0),
    ('draw a heart and a star', 0),
    ('draw a heart color blurple', 0),
    ('blah blah', 1),
    ('menu', 1),
])
def test_exit_status(monkeypatch, command, status):
    monkeypatch.setattr('sys.argv', ['run.py', command])
    try:
        run.main()
        code = 0
    except SystemExit as stop:
        code = stop.code
    assert code == status
