# ASCII Art Generator

[![CI](https://github.com/JoaoTomas991/ascii-art-generator/actions/workflows/ci.yml/badge.svg)](https://github.com/JoaoTomas991/ascii-art-generator/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.12+](https://img.shields.io/badge/python-3.12%2B-blue.svg)

Draw ASCII art by typing plain English: shapes, text, patterns, emoji faces, animals and your own images. It runs in the terminal, and in your browser with nothing to install.

**[Try it in your browser](https://joaotomas991.github.io/ascii-art-generator/)** (nothing is uploaded; the Python runs on your machine)

[![The browser version drawing a rainbow heart](docs/images/web-demo.png)](https://joaotomas991.github.io/ascii-art-generator/)

In the browser, **Copy as image** copies a drawing as a picture with its colors, ready to paste into WhatsApp, Telegram or any other chat.

## Quick start

```bash
pipx install "ascii-art-generator[all] @ git+https://github.com/JoaoTomas991/ascii-art-generator.git"

ascii-art-generator "draw a heart size 2 color red"   # one command, then exit
ascii-art-generator                                   # interactive menu
ascii-art-generator --intelligent                     # type commands freely
```

No Python? Download a ready-made executable for Windows, macOS (Apple Silicon) or Linux from [Releases](https://github.com/JoaoTomas991/ascii-art-generator/releases). Other ways to install, including Windows notes, are in [docs/installation.md](docs/installation.md).

![The interactive menu in a terminal](docs/images/cli-menu.png)

## What it can do

- **Shapes:** rectangle, circle, triangle, heart, diamond, spiral, tree, star, hexagon, oval, arrow, pentagon, butterfly, flower.
- **Text:** `write HELLO with font slant`, with real FIGlet fonts when `pyfiglet` is installed.
- **Styling:** colors (including `rainbow` and lists such as `color red and blue`), 32 fill patterns and 16 border styles. `style braille` and `style shaded` redraw a shape in Braille dots, with smoother edges and shading.
- **Emoji and animals:** a face with a mood (`draw a sad emoji`), or a cat, dog, rabbit, owl and more.
- **Images:** `convert image photo.png width 80 color` turns a picture into colored ASCII. Options for tone (`auto`, `contrast N`, `gamma N`, `dither`, `invert`), edges (`edges`), a region (`crop L T W H`), the character set (`ramp NAME`) and Braille dots (`braille`).
- **Banners, boxes, patterns and small animations.**
- **Teachable moods:** `teach ecstatic as happy`, remembered between sessions.

![Four commands and their output in a terminal](docs/images/cli-gallery.png)

## Example commands

```
draw a rectangle 10x5
make a circle with radius 8 color blue
draw a heart size 4 color rainbow
write HELLO with font slant color cyan
make a rectangle 12x5 color cyan style dotted
draw a heart size 4 style shaded color red
draw a happy face
draw a big cat color yellow
make a circle with radius 5 color blue and a rectangle 10x5 color red
convert image /path/to/photo.png width 80 color
convert image /path/to/photo.png width 100 auto edges braille
```

The command reference (shapes, colors, fills, borders, image options), the three ways to run it and the known limitations are in [docs/usage.md](docs/usage.md).

## Documentation

- [Installation and running](docs/installation.md): pipx, virtual environments, Windows, standalone executables.
- [Usage](docs/usage.md): modes, command reference, limitations.
- [Development](docs/development.md): project structure, tests, the browser build, releases.
- [Architecture decisions](docs/adr/): why things are built the way they are.
- [Changelog](CHANGELOG.md) and [Roadmap](ROADMAP.md)
- [Contributing](CONTRIBUTING.md)

## License

MIT; see [LICENSE](LICENSE). Two bundled Claude Code skills by other authors keep their own licenses; see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
