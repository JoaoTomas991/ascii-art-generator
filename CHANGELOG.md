# Changelog

All notable changes to this project are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- A pytest regression suite in `tests/` (`make pytest`), which CI runs on Windows, Linux and macOS. `make test` still works without extra packages.

### Changed

- A direct command that is not understood now exits with status 1. It used to exit with 0, so a script could not tell.
- An unknown color (`draw a heart color blurple`) prints a message with the available colors. The shape is still drawn.

### Fixed

- `and` and commas inside a text are kept: `write hello, world` and `make a banner with text salt and pepper` used to lose everything after the first word. `write HELLO and draw a heart` and `write HELLO and a red heart` are still two commands, but `write HELLO and a cute cat` is now one text.
- A fill named before the shape is applied: `draw a dotted heart`, `draw a hollow rectangle 10x5`.
- `box` and `banner` without a verb keep a shape name in their text or border: `box hello with border star` used to draw a star.
- `color red, style dotted` no longer reads the color as `red,`.

## [2.0.0] - 2026-12-18

The major version marks the new browser interface. Terminal commands and their output are the same as in 1.1.1.

### Changed

- Browser version: new dark neon look (gradient glows, glass panels, a terminal-style result window), and two tabs, **Draw** and **Image**, that share one result panel. Open the Image tab directly with `#image` in the URL; a `?cmd=` link still opens Draw.
- Browser version, Image tab: drag and drop, a thumbnail of the chosen file, and every `convert image` option: width, ramp, contrast, gamma, true colour, auto contrast, invert, dither, edges, braille and crop. They build the same `convert image ...` command the terminal parses. The result of an image conversion is not written to the `?cmd=` link, because the uploaded file only exists in that tab.

## [1.1.1] - 2026-12-18

### Changed

- Every border style now works on shapes, banners and boxes. `wavy`, `light`, `star` and `plus` used to do nothing on a shape (`draw a rectangle 6x3 with border wavy` printed no frame), and `fancy`, `rounded`, `dotted`, `thick`, `3d`, `shadow` and `double_line` used to fall back to the `#` frame on a banner or a box. There are 16 styles now, up from 12 for shapes. Output for the styles that already worked is unchanged.
- `with dotted border`, `with plus border`, `with cross border` and `with shadow border` are read as borders. They used to be read as a fill or a font, and on a banner the word ended up in the text. A banner or box text also stops before a trailing `with`: `make a banner hello with border dotted` gives `HELLO`, where it used to give `HELLO WITH`.
- `light` followed by a color (`box hello light blue`) is part of the color, not a `light` border. A word that is also a border style (`light`, `dotted`, `shadow`, `star`, `wavy`, `plus`) keeps its other meaning: `box first light border fancy` keeps `LIGHT` in the text, and on a shape `wavy`, `light`, `star` and `plus` are a frame only when `border` or `edge` is in the command (`draw a tree 6 with a star` draws no frame).

## [1.1.0] - 2026-11-28

### Added

- `convert image` options `auto`, `contrast N`, `gamma N`, `dither`, `invert`, `ramp NAME`, `edges`, `braille` and `crop L T W H`, in any order after the path.
- `style braille` and `style shaded` for shapes: the shape is redrawn in Unicode Braille dots, in the same lines and columns, with smoother edges. `shaded` also shades the inside, lit from the top left. For example `draw a heart size 4 style shaded color red`.
- A color list on one shape, as in `make a rectangle 8x4 color red and blue` or `color red, blue, green`: the colors cycle one per line, like `rainbow`. It used to keep only the first color.
- A color named before the shape is applied: `draw a red heart`, `make a pink banner with text HI`. `black` is the exception, because `a black cat` describes the cat; write `color black` for that.
- Browser version: a **Copy as image** button that copies the drawing as a PNG, for sharing in WhatsApp, Telegram and other chat apps. A picture keeps the colours and the shape on any screen, including a phone, where the same drawing pasted as text loses its colours and wraps. Browsers that cannot copy images download the file instead.

### Changed

- Fill patterns keep the parts of a shape that are one character wide. The tip of a star's leg, the point of a triangle or a stretch of the spiral used to vanish where the pattern had a gap (`draw a star 5 style dotted` lost one of its two feet).
- Banners and boxes accept every color the shapes do, including `rainbow` and the `light_*` colors, which they used to ignore.
- `convert image` resizes with LANCZOS and draws transparent areas as white instead of black.
- `convert image` output is at most 400 lines tall. A very tall image, or a thin `crop`, is made narrower to keep its proportions, where it used to print thousands of lines.
- `convert image` reports an option with a bad value (`gamma -1`, `crop` with three numbers, `ramp` without a name) instead of answering that the image was not found.
- Browser version: **Copy text** no longer includes trailing spaces on each line or blank lines at the start and end.
- `make version` reads the version from the package instead of repeating it in the Makefile.

Ideas for what comes next are in [ROADMAP.md](ROADMAP.md).

## [1.0.0] - 2026-10-25

First public release.

### Added

- English commands for shapes, text, patterns, colors and styles, such as `draw a heart size 4 color rainbow`. Several commands can be joined with "and".
- 14 shapes: rectangle, circle, triangle, heart, diamond, spiral, tree, star, hexagon, oval, arrow, pentagon, butterfly and flower.
- Text to ASCII with four named fonts (`small`, `block`, `banner`, `shadow`) and, when `pyfiglet` is installed, any other FIGlet font (for example `slant`). Without `pyfiglet`, built-in 5-line fonts are used.
- 32 fill patterns, always applied inside the shape's own outline, plus border styles, banners and boxes.
- Colors, including `rainbow`, which cycles one color per line.
- Random emoji faces with 13 moods (`draw a sad emoji`) and nine animals, drawn as a coin, a framed portrait or a themed scene. `face`, `smiley` and `smile` work as synonyms of `emoji`.
- Image to ASCII conversion, with optional 24-bit color per character (`convert image photo.png width 80 color`). It needs Pillow.
- Mood words you can teach (`teach ecstatic as happy`). They are saved between sessions.
- Menu mode, intelligent mode and one-shot commands, with an animated startup banner. `--no-animation` turns the animation off.
- A browser version that runs the same Python code through Pyodide, published on GitHub Pages. Nothing is uploaded.
- Standalone executables for Windows, macOS (Apple Silicon) and Linux, attached to every `v*` release.
- The `ascii-art-generator` command (and the short alias `ascii-generator`), installable with pipx, uv or pip. `--version` shows which copy of the code is running.
- Continuous integration on Windows, Linux and macOS with Python 3.12, 3.13 and 3.14.

### Changed

- The project is now called ASCII Art Generator. It was called ASCII Generator during development, and `ascii-generator` is kept as an alias for the command.

[Unreleased]: https://github.com/JoaoTomas991/ascii-art-generator/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/JoaoTomas991/ascii-art-generator/compare/v1.1.1...v2.0.0
[1.1.1]: https://github.com/JoaoTomas991/ascii-art-generator/compare/v1.1.0...v1.1.1
[1.1.0]: https://github.com/JoaoTomas991/ascii-art-generator/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/JoaoTomas991/ascii-art-generator/releases/tag/v1.0.0
