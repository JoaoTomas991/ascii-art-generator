# Development

For the contribution workflow (issues, branches, pull requests) see [CONTRIBUTING.md](../CONTRIBUTING.md).

## Architecture

![How a command becomes ASCII art: the terminal or the browser sends an English command to ENCommandParser, ASCIIArtCLI runs a generator and styles the result, and the output goes back as ANSI text](images/architecture.svg)

A command typed in the terminal goes to `ENCommandParser` (in `cli.py`), which turns the English text into a `{command, params}` dictionary. `ASCIIArtCLI.execute_parsed_command` calls the matching generator, then applies color, fill and border, and prints ANSI text.

The browser version runs the same Python code inside Pyodide. `web_bridge.run_command` uses the same parser and executor, captures what they print, and the page turns the ANSI codes into HTML. Taught mood words are the only data that persists, in `learned_words.json`. `pyfiglet` and Pillow are optional: without `pyfiglet` the built-in fonts are used, and without Pillow only `convert image` stops working.

## Project structure

```
ascii_art_generator/
├── __init__.py         # package version (__version__)
├── ascii_art.py        # base shapes, fonts, patterns, banners, animations
├── cli.py              # ENCommandParser + command-line interface
├── smart_generator.py  # advanced shapes, fill/border patterns, random generation
├── image_art.py        # image-to-ASCII conversion (the one module that needs Pillow)
├── learned_words.py    # persistence for user-taught mood synonyms
├── animal_scenes.py    # random animal in a coin / frame / scene
├── emoji_art.py        # random emoji face composed from head, eyes, brows, mouth and extras
├── pixel_canvas.py     # dot canvas printed as Braille characters (`style braille`, `style shaded`)
├── console.py          # UTF-8 stdout setup shared by the entry points
├── install_info.py     # `--version` info and stale installed-copy warning
├── intro.py            # animated startup banner and the live menu animation
├── web_bridge.py       # run_command(): runs a command and returns its output (used by the web page)
└── main.py             # entry point

run.py             # startup script (menu / intelligent / direct command)
web/               # static browser version (index.html, style.css, app.js)
scripts/build_web.py  # builds web/ + the zipped package into _site/
setup.py           # packaging; provides the "ascii-art-generator" command
start.sh           # interactive startup menu (Unix only)
Makefile           # run, test and `make web` shortcuts (Unix only)
tests/             # pytest suite: commands, borders, image conversion, smart mode
requirements-dev.txt  # requirements.txt plus pytest
requirements.txt   # Pillow (image-to-ASCII) and pyfiglet (FIGlet text fonts), both optional
docs/adr/          # architecture decision records
docs/images/       # screenshots and the architecture diagram
.github/workflows/ # CI (ci.yml), executables (build-executables.yml), GitHub Pages (pages.yml)
```

## Adding a shape or a style

1. Write the generator: base shapes go in `ascii_art.py` (they return a `str`), advanced shapes and
   fill or border patterns in `smart_generator.py` (they return a list of lines; wrap output from
   `ascii_art.py` in `_normalize_lines` before iterating it).
2. Register its words in the matching `*_SYNONYMS` dictionary of `ENCommandParser`. A repeated key in
   a Python dictionary silently replaces the earlier one, so search first.
3. Map it in `shape_to_command`, and store the number under the same parameter name that
   `execute_parsed_command` reads.
4. Run real commands, add a test in `tests/`, then update [usage.md](usage.md) and the
   [`ascii-art` catalog](../.claude/skills/ascii-art/SKILL.md).

Record a significant, hard-to-reverse design decision as an [ADR](adr/README.md). Coding agents should
also read [AGENTS.md](../AGENTS.md).

## Testing

The regression suite in `tests/` runs with pytest on every platform:

```bash
python -m pip install -r requirements-dev.txt
python -m pytest            # or: make pytest
```

It runs real commands and checks what they print: shapes, fills, borders, text, emoji, image
conversion and the random generators. Tests never touch your own `learned_words.json`. Add a case when
you fix a bug or add a feature; the `draw` fixture in `tests/conftest.py` runs a command and returns its
output.

There is also a quick smoke test that does not need pytest. On Linux and macOS:

```bash
make test
```

It runs four checks:

1. The main functions of `ascii_art.py` import.
2. The command parser can be created.
3. Every border style the parser accepts is drawn.
4. A set of border-parsing cases gives the expected output.

Windows has no `make`; the first two checks run like this anywhere:

```bash
python -c "from ascii_art_generator.ascii_art import draw_rectangle, draw_circle, draw_heart, draw_diamond, text_to_ascii; print('Import tests: OK')"
python -c "from ascii_art_generator.cli import ENCommandParser; p = ENCommandParser(); print('Parser tests: OK')"
```

CI ([`ci.yml`](../.github/workflows/ci.yml)) runs on Windows, Linux and macOS with Python 3.12, 3.13
and 3.14. On all of them it runs checks 1 to 3 and the pytest suite, installs the package, runs
`--help` and two command smoke tests, and compiles the sources. Linux and macOS also run
`bash -n start.sh` and `make test`. A second job builds the source distribution and wheel and validates
them with `twine check`.

## Browser version

The live site is <https://joaotomas991.github.io/ascii-art-generator/>.

The `web/` folder is a static page that runs the real generator inside your
browser through [Pyodide](https://pyodide.org) (Python compiled to WebAssembly).
The **Draw** tab takes the same English commands or an example; the **Image**
tab (`#image` in the URL) converts a picture with the `convert image` options.
Both show the result in one panel, and nothing is uploaded anywhere. The first visit downloads about 10 MB of Python runtime.

```bash
make web            # builds _site/ and serves it on http://localhost:8000
```

`make web` (or `python3 scripts/build_web.py --serve`) needs no extra packages.
Open `http://localhost:8000/?cmd=draw+a+heart` to start with a command already
run. After you run a command, the page's "Copy link" button copies a link like
that, so you can share a drawing.

To publish it on GitHub Pages, set **Settings > Pages > Source** to "GitHub
Actions" once. After that `.github/workflows/pages.yml` redeploys the site on
every push to `main` that touches `web/`, the package, the build script or the
workflow itself, and it can also be started by hand from the Actions tab.

## Executables

[`build-executables.yml`](../.github/workflows/build-executables.yml) uses
[PyInstaller](https://pyinstaller.org/) to build Windows, macOS and Linux executables and smoke-tests
each one. It runs for every `v*` tag, attaching the files to that release. To build from any other
commit, open the *Actions* tab, choose *Build executables* → *Run workflow*, and download the files
from the run's *Artifacts* section (they come zipped).

To build locally (PyInstaller can only target the OS it runs on):

```bash
pip install pyinstaller -r requirements.txt
pyinstaller --onefile --name ascii-art-generator --collect-data pyfiglet run.py
# output: dist/ascii-art-generator (dist\ascii-art-generator.exe on Windows)
```

## Releasing

1. On a `release/vX.Y.Z` branch, set the version in `setup.py` and `ascii_art_generator/__init__.py`.
2. In [CHANGELOG.md](../CHANGELOG.md), turn `[Unreleased]` into `[X.Y.Z] - YYYY-MM-DD`, leave an empty
   `[Unreleased]` above it, and update the links at the bottom.
3. Run `make test`, `make pytest` and `make version`, open a pull request, and merge it when CI passes.
4. Create an annotated tag on the merge commit and push it:
   `git tag -a vX.Y.Z -m vX.Y.Z <merge-commit> && git push origin vX.Y.Z`.
5. Check that the release appears with its three executables.

With Claude Code, the [`release-check` skill](../.claude/skills/release-check/SKILL.md) audits the
branch first.
