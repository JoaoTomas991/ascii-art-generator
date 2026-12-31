"""Border parsing: words that are also fills, fonts, colors or plain text."""

import pytest

from ascii_art_generator.cli import ENCommandParser
from ascii_art_generator.smart_generator import SmartGenerator


def parse(command: str) -> dict:
    return ENCommandParser().parse_command(command)


def test_every_border_the_parser_accepts_is_drawn():
    assert set(ENCommandParser.BORDER_STYLE_SYNONYMS) <= set(SmartGenerator.BORDER_STYLES)


@pytest.mark.parametrize('style', [s for s in SmartGenerator.BORDER_STYLES if s != 'none'])
@pytest.mark.parametrize('command', ['draw a rectangle 6x3', 'make a banner hello', 'make a box with text hello'])
def test_every_border_changes_the_drawing(draw, command, style):
    framed = draw(f'{command} border {style}').text
    # A banner or a box always has a frame, '#' by default. 'simple' is that
    # frame, and 'fancy' looks the same on a banner (it is '#' plus padding).
    if (style == 'simple' and 'hello' in command) or (style == 'fancy' and 'banner' in command):
        assert '####' in framed
    else:
        assert framed != draw(f'{command} border none').text
    if 'hello' in command:
        assert 'HELLO' in framed


def test_fill_is_kept_before_a_border(draw):
    assert draw('draw a heart size 2 dotted border double').text != draw('draw a heart size 2 border double').text


def test_with_style_border_equals_border_style(draw):
    assert draw('make a banner hello with dotted border').text == draw('make a banner hello with border dotted').text


def test_border_word_stays_in_the_text_before_border_color(draw):
    assert 'FIRST LIGHT' in draw('box first light border color red').text


def test_banner_text_stops_before_with():
    parsed = str(parse('banner hello with dotted border light blue'))
    assert 'HELLO' in parsed
    assert 'WITH' not in parsed


def test_shadow_font():
    assert parse('write hello with shadow border')['params']['font'] == 'shadow'


def test_light_border_before_a_color():
    assert parse('box hello with light blue border')['params']['border'] == 'light'


def test_bare_word_is_not_a_frame_on_a_box_with_a_size(draw):
    assert draw('draw a box 10x5 color red wavy').raw == draw('draw a rectangle 10x5 color red wavy').raw
