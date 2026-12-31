"""`convert image` in each mode, on a small generated picture."""

import pytest

pytest.importorskip('PIL')

from PIL import Image, ImageDraw  # noqa: E402


@pytest.fixture
def convert(draw, tmp_path, monkeypatch):
    """Convert a red ellipse on white, 40 characters wide."""
    # A relative path: an absolute one could hold words the parser reads.
    monkeypatch.chdir(tmp_path)
    image = Image.new('RGB', (80, 60), 'white')
    ImageDraw.Draw(image).ellipse((10, 8, 70, 52), fill=(200, 40, 40))
    image.save('test.png')
    return lambda options='': draw(f'convert image test.png width 40 {options}'.strip())


@pytest.mark.parametrize('options', [
    '', 'color', 'braille', 'auto dither', 'edges', 'ramp blocks invert',
    'contrast 1.5 gamma 0.8', 'crop 5 5 40 30',
])
def test_modes_draw_a_picture(convert, options):
    out = convert(options)
    rows = out.text.strip('\n').split('\n')
    assert len(rows) > 5
    assert {len(row) for row in rows} == {40}
    assert len(set(rows)) > 1, 'every row is the same'


def test_color_is_24_bit(convert):
    assert '\x1b[38;2;' in convert('color').raw


@pytest.mark.parametrize('options, message', [
    ('gamma -1', "Invalid option 'gamma -1'"),
    ('crop 1 2 3', "Invalid option 'crop 1 2 3'"),
    ('ramp', "Invalid option 'ramp'"),
    ('ramp nope', "Unknown ramp 'nope'"),
])
def test_bad_options_are_reported(convert, options, message):
    assert message in convert(options).text


def test_missing_file(draw):
    assert 'Image not found' in draw('convert image does-not-exist.png').text
