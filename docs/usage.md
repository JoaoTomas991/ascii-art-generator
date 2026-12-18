# Usage

Everything is driven by plain English commands. Install first (see [installation.md](installation.md)),
or use the [browser version](https://joaotomas991.github.io/ascii-art-generator/), which needs no install.

## Three ways to run it

There are three ways to drive the generator, shown below with the installed
`ascii-art-generator` command. Running from a clone without installing is covered in
[installation.md](installation.md#running-without-installing).

### Menu mode (interactive)

```bash
ascii-art-generator
```

Shows an animated banner and a menu with the basic shapes, patterns, text, image conversion, random generators and animations, laid out in up to three columns so it fits on a normal terminal. The other shapes (star, hexagon, oval, arrow, pentagon, butterfly, flower) are reached by typing a command in intelligent mode.

### Intelligent mode (natural language, inside the menu)

From the menu, choose `i` to enter intelligent mode and type commands freely in English:

```bash
ascii-art-generator --intelligent
```

The interactive modes open with an animated banner (plain ANSI, no extra
packages). It is skipped automatically when the output is not a terminal; pass
`--no-animation`, set `ASCII_GENERATOR_NO_ANIMATION=1`, or use `TERM=dumb` to turn it off.

`ascii-art-generator --version` shows which code the command is running (editable
install, installed copy or source checkout, plus the git branch). A regular
install is a snapshot of the sources; if it falls behind the project folder the
command prints a warning on startup. For development, install it editable so it
always follows the folder: `uv tool install --editable .` or `pipx install --editable .`

### Direct command (single line, non-interactive)

```bash
ascii-art-generator "draw a rectangle 10x5"
ascii-art-generator "make a circle with radius 8 color blue"
ascii-art-generator "write HELLO with font banner"
```

## In the browser

Open <https://joaotomas991.github.io/ascii-art-generator/>. The **Draw** tab takes the same commands as the
terminal, or click an example. The **Image** tab converts a picture from your computer (drop it on the box or
click to choose it) with the options of `convert image`: width, ramp, contrast, gamma, true colour, auto contrast,
invert, dither, edges, braille and crop. Nothing is uploaded. Both tabs show the result in the same panel.
`https://joaotomas991.github.io/ascii-art-generator/#image` opens the Image tab. **Copy text** copies the drawing as plain text. **Copy as image** copies it as a PNG picture, which is the way to share a drawing in WhatsApp, Telegram or another chat app: pasted as text it loses its colours and wraps on a phone screen, and a picture does neither. A browser that cannot copy images downloads the file instead. After you run a command, **Copy link** copies a URL
like `https://joaotomas991.github.io/ascii-art-generator/?cmd=draw+a+heart` that opens the page with that
command already run. The first visit downloads about 10 MB of Python runtime. For how the page is built and
published, see [development.md](development.md#browser-version).

## What it can do

- Shapes: rectangle, circle, triangle, heart, diamond, spiral, tree, star, hexagon, oval, arrow, pentagon, butterfly, flower
- Text to ASCII: 4 named fonts (`small`, `block`, `banner`, `shadow`), rendered with real FIGlet fonts when pyfiglet is installed, which also accepts any other FIGlet font name (e.g. `write HELLO with font slant`). Without pyfiglet, simpler built-in 5-line fonts are used
- Patterns: gradient, checkerboard, abstract/random art
- Random generators: emojis and animals. A random emoji is a big face composed from a head, eyes, brows, a mouth and extras (13 moods, from happy and wink to angry and sleepy; see `emoji_art.py`), about the size of a big animal. Naming a mood (`draw a sad emoji`) picks a matching face. A random animal is composed as a coin, a framed portrait or a themed scene (meadow, rain, snow, beach, space, forest), e.g. a "$DOG" coin; see `animal_scenes.py`. Naming a specific animal (cat, dog, rabbit, bear, fish, penguin, owl, crow, raven) always draws that animal, while asking for "an animal" or "a creature" picks one of them at random. Add `big`/`large`/`huge`/`giant` for a bigger, more detailed drawing (e.g. `draw a big cat`)
- Banners and boxes with custom text
- Terminal animations: spinner, progress bar, and an animated startup banner whose rainbow keeps moving while the menu waits for your choice
- Browser version: the same generator running on a web page, see [In the browser](#in-the-browser)
- Styling: color (ANSI: red, green, blue, yellow, cyan, magenta, white, black + `bright_*` variants, plus `rainbow`/`multicolor`, which cycles a color per line, and a list such as `color red and blue`, which cycles those colors per line; the color can also come before the shape, as in `draw a red heart`, except `black`, which must follow `color`), up to 32 fill patterns (always applied inside the shape's own silhouette, never replacing it), and several border styles. Two more styles redraw a shape in Unicode Braille dots, in the same lines and columns: `style braille` gives smoother edges (`draw a heart size 4 style braille`), and `style shaded` also shades the inside, lit from the top left. They need a font with Braille glyphs. See [`.claude/skills/ascii-art/SKILL.md`](../.claude/skills/ascii-art/SKILL.md) for the full catalog with functions and files
- Moods (teachable): `happy`, `sad`, `angry`, `calm`, `sleepy`, recognized anywhere in a command and applied as a default color (unless you already gave one explicitly). Teach new synonyms with `teach <word> as <mood>` (e.g. `teach ecstatic as happy`), either in intelligent mode or as a direct one-shot command; taught words persist across sessions in `~/.config/ascii_generator/learned_words.json`. See [`docs/adr/0001-taught-mood-synonyms.md`](adr/0001-taught-mood-synonyms.md) for why this is deliberately a small, taught dictionary rather than automatic word detection or NLP.
- Image to ASCII: `convert image <path> [width N] [color] [invert] [auto] [dither] [contrast N] [gamma N] [ramp NAME] [edges] [braille] [crop L T W H]` converts a real image file (PNG/JPG/...) into ASCII art using a brightness ramp, with an option for true 24-bit color per character. `auto` stretches the contrast, `dither` smooths the shading, `contrast` and `gamma` tune the tones, and `ramp` picks `standard`, `detailed` or `blocks`, `edges` emphasizes outlines, `braille` draws with Unicode Braille characters (2x4 dots each, about eight times the detail, always dithered; it needs a font with Braille glyphs), and `crop L T W H` converts only a region given as percentages of the image (left, top, width, height). A picture is at most 400 lines tall: a very tall image or a thin crop comes out narrower than the width you asked for, with its proportions kept. An option with a bad value, such as `gamma -1`, is reported instead of being read as part of the path. Transparent areas are drawn as white (requires Pillow; see [Requirements](installation.md#requirements)).

## Example commands

```
draw a rectangle 10x5
make a circle with radius 8 color blue
draw a heart size 2
write HELLO
make a rectangle 8x4 with color cyan
make a rectangle 8x4 with color cyan style dotted
make a spiral 20
make an emoji
make a circle with radius 5 color blue and a rectangle 10x5 color red
draw a happy dog
teach ecstatic as happy
draw an ecstatic heart
draw a heart size 4 color rainbow
draw a star 8 color yellow
make an oval 30x8 color green
convert image /tmp/photo.png width 80 color
```

## Known limitations

- No GIF animations (terminal only); colors depend on the terminal's ANSI support.
- The `"and"` compound-command separator is word-based. A color list after the `color` keyword works (`"with color red and blue"`), but a list without the keyword (`"a red and blue heart"`) is still read as two commands, and only the last color is kept (`"a heart red and blue"` keeps only the first).
- The menu animation redraws lines that are already on screen, so it needs an interactive terminal at least 66 columns wide, and it only animates the lines still visible. The whole banner and menu fit in about 24 rows at 69 columns or more (3 menu columns), and about 29 rows at 66 to 68 columns (2 columns). Otherwise the banner is drawn static.
- The browser version refuses any size above 300, so a typo cannot freeze the tab. The Image tab keeps the width between 10 and 200 columns; the terminal has no such cap.
- In the browser, **Copy link** only reproduces a Draw command. After an image conversion the link has no `?cmd=`, because the picture exists only in that tab, and a `?cmd=` link always opens Draw even with `#image` in it.
- `teach` can only alias a new word to one of the 5 built-in moods, and it cannot create a new mood or a new visual effect.
