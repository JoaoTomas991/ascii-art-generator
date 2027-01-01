# Usage

Everything is driven by plain English commands. Install first (see [installation.md](installation.md)),
or use the [browser version](https://joaotomas991.github.io/ascii-art-generator/), which needs no install.

- [Ways to run it](#ways-to-run-it)
- [In the browser](#in-the-browser)
- [How commands are read](#how-commands-are-read)
- [Shapes](#shapes)
- [Text, banners and boxes](#text-banners-and-boxes)
- [Colors](#colors)
- [Fill patterns and Braille styles](#fill-patterns-and-braille-styles)
- [Borders](#borders)
- [Patterns and generated art](#patterns-and-generated-art)
- [Emoji and animals](#emoji-and-animals)
- [Moods](#moods)
- [Image to ASCII](#image-to-ascii)
- [Known limitations](#known-limitations)

## Ways to run it

The examples use the installed `ascii-art-generator` command. To run from a clone without
installing, see [installation.md](installation.md#running-without-installing).

| Mode | Command | What it does |
|---|---|---|
| Menu | `ascii-art-generator` | Banner and a menu of options. It asks for each value, including the drawing character |
| Intelligent | `ascii-art-generator --intelligent` | Type commands one after another. Also reachable with `i` from the menu |
| Direct | `ascii-art-generator "draw a heart"` | Runs one command and exits. Quote the command |

The menu covers the basic shapes, patterns, text, image conversion, random generators and animations.
Star, hexagon, oval, arrow, pentagon, butterfly and flower are not in it: type a command for them in
intelligent or direct mode.

In intelligent mode, `menu` (or `m`) goes back to the menu, `q` (or `quit`, `exit`) leaves, and
`teach <word> as <mood>` adds a [mood word](#moods).

### Command-line options

| Option | Effect |
|---|---|
| `-i`, `--intelligent` | Start in intelligent mode |
| `-c TEXT`, `--command TEXT` | Run a command, same as passing it as the argument |
| `--color NAME`, `--font NAME` | Add `color NAME` or `font NAME` to a direct command |
| `--size N`, `--width N`, `--height N`, `--radius N` | Add a dimension to a direct shape command |
| `--no-animation` | Skip the animated banner |
| `--version` | Show the version and which code is running |
| `-h`, `--help` | Show the built-in help |

`--color`, `--font` and the dimension options are appended to the command as words. Use the
dimension options with shapes only: after `write` they become part of the text. With
`convert image`, put the options inside the quoted command instead.

The animated banner is also skipped when the output is not a terminal, when
`ASCII_GENERATOR_NO_ANIMATION=1` is set, or with `TERM=dumb`.

`--version` reports an editable install, installed copy, source checkout or standalone executable,
plus the git branch when there is one. A regular install is a snapshot of the sources. If it falls
behind the folder it was installed from, the command prints a warning on startup. For development,
install it editable: `uv tool install --editable .` or `pipx install --editable .`

## In the browser

Open <https://joaotomas991.github.io/ascii-art-generator/>. Nothing is uploaded. The first visit
downloads about 10 MB of Python runtime.

- **Draw** tab: the same commands as the terminal, or click an example.
- **Image** tab (`#image` in the URL): drop a picture on the box or click to choose it, then set the
  [image options](#image-to-ascii).

Both tabs show the result in the same panel, with these buttons:

- **Copy text** copies the drawing as plain text.
- **Copy as image** copies it as a PNG with its colors. Use this for WhatsApp, Telegram and other chat
  apps: pasted as text, a drawing loses its colors and wraps on a phone screen. A browser that cannot
  copy images downloads the file instead.
- **Copy link** (after a Draw command) copies a URL that opens the page with that command already run,
  such as `https://joaotomas991.github.io/ascii-art-generator/?cmd=draw+a+heart`.

For how the page is built and published, see [development.md](development.md#browser-version).

## How commands are read

A command names a verb, what to draw, and then any sizes and styles:

```
draw a heart size 4 color red style dotted border double
```

- **Verbs** such as `draw`, `make`, `create`, `show` and `generate` are interchangeable. `write`,
  `type`, `print` and `convert` mean text.
- **A bare number** sets the size of the shape: `draw a star 8`. `10x5` sets width and height.
- **Put borders after the shape.** Border words before it are ignored. Colors, moods and fills may come
  before (`draw a dotted red heart`).
- **Several drawings** are joined with `and` or a comma:
  `make a circle 5 color blue and a rectangle 10x5 color red`. `then` does not split a command.
- **Words that are not understood are skipped**, so a misspelled style draws the plain shape. An unknown
  color after `color` is reported, and the drawing is made without it.
- **Exit status:** a direct command that is not understood exits with status 1.

## Shapes

| Shape | Also accepted | A number means | Default |
|---|---|---|---|
| `rectangle` | `rect`, `square` | `WxH`; one number gives `N` by `N` | 40x8 |
| `triangle` | `tri`, `pyramid` | height | 8 |
| `circle` | `circ`, `ball`, `wheel` | radius | 8 |
| `heart` | | size, 1 to 8 | 6 |
| `diamond` | `rhombus` | size | 8 |
| `tree` | `christmas`, `pine` | height | 8 |
| `spiral` | `snail`, `volute` | size | 18 |
| `star` | | size, 3 to 12 | 7 |
| `hexagon` | `hex` | size | 8 |
| `oval` | `ellipse` | `WxH`; one number is the width | 40x8 |
| `arrow` | | size | 8, pointing right |
| `pentagon` | | size | 8 |
| `butterfly` | | size, 5 or more | 8 |
| `flower` | | size, 4 or more | 7 |

Triangles and arrows take a direction (`up`, `down`, `left`, `right`) after the word `pointing`,
`facing` or `direction`: `draw a triangle 5 pointing down`, `draw an arrow pointing left`.

Dimensions can also be named: `size 4`, `width 12 height 4`, `radius 6`.

## Text, banners and boxes

```
write HELLO
write HELLO with font slant color cyan
make a banner with text HI width 30
make a box with text HI color green border double
```

A text may contain `and` and commas: `write hello, world`. What follows them is a new command only when
it starts with a verb or names a shape, with or without a size, color or style: `write HELLO and draw a
heart`, `write HELLO and a big red heart`. Other words make it text: `write you and my heart`.

The text ends at `with`, `font`, `style`, `color`, `fill`, `pattern`, `border` or `edge`, and it is
drawn in upper case.

There are four named fonts: `small` (default), `block`, `banner` and `shadow`. With
[pyfiglet](https://pypi.org/project/pyfiglet/) installed they are real FIGlet fonts and any other
FIGlet font name also works, such as `slant`; an unknown name falls back to `small`. Without pyfiglet,
simpler built-in 5-line fonts are used, and characters they lack appear as `?`.

A banner is 50 columns wide unless you give a `width`. A box fits its text.

## Colors

```
draw a heart color red
draw a pink heart
draw a heart size 4 color rainbow
make a rectangle 8x4 with color red and blue
```

| Color | Also accepted |
|---|---|
| `red` | `crimson`, `ruby` |
| `green` | `emerald` |
| `blue` | `azure`, `cobalt` |
| `yellow` | `gold`, `amber` |
| `cyan` | `turquoise` |
| `magenta` | `purple`, `violet` |
| `white`, `black` | |
| `light_red` | `lightred`, `pink` |
| `light_green`, `light_blue`, `light_yellow`, `light_cyan`, `light_magenta` | the same names without `_` |
| `rainbow` | `multicolor`, `multicolour` |

- `rainbow`, and a list such as `color red, blue, green`, give one color per line, in turn.
- `bright_red` and the other `bright_*` names work only after the word `color`.
- `black` must also follow `color`, because in `a black cat` it describes the cat.
- Write `light_blue` or `lightblue`. `light blue` in two words gives plain blue.

Colors are ANSI codes, so they depend on the terminal.

## Fill patterns and Braille styles

Choose a fill with `style <name>` after the shape, or name it before (`draw a dotted heart`). The pattern is applied inside the shape's own
outline.

```
draw a heart size 4 style dotted
make a circle 8 style checkerboard
draw a star 8 style empty
```

| Group | Names |
|---|---|
| Basic | `solid` (default), `empty` or `hollow` (outline only) |
| Lines | `striped`, `horizontal_stripes`, `vertical_stripes`, `diagonal`, `anti_diagonal`, `wave`, `zigzag` |
| Grids | `cross`, `crosshatch`, `x_pattern`, `grid`, `checkerboard`, `dense_checkerboard`, `honeycomb` |
| Scattered | `dotted`, `dots`, `stars`, `plus_signs`, `mixed`, `random`, `sparse_random`, `dense_random` |
| Gradients | `left_gradient` or `gradient`, `right_gradient`, `top_gradient`, `bottom_gradient`, `center_gradient`, `dense_gradient` |
| Curves | `spiral_pattern`, `concentric` |

Two more styles redraw a shape in Unicode Braille dots, in the same lines and columns:

- `style braille` gives smoother edges.
- `style shaded` also shades the inside, lit from the top left.

Both need a font with Braille glyphs. Fill patterns and Braille styles apply to shapes, not to banners
or boxes.

## Borders

Choose a border with `border <name>`. It works on shapes, banners and boxes.

```
draw a heart size 2 border double
make a banner hello border rounded
```

| Names | Also accepted |
|---|---|
| `simple` | `normal` |
| `double`, `dashed`, `dotted`, `wavy`, `bold`, `thick`, `shadow`, `star` | |
| `light` | `thin` |
| `fancy` | `decorative` |
| `rounded` | `curved` |
| `3d` | `three-d`, `threed` |
| `double_line` | `double-line`, `box` |
| `plus` | `cross` |

`none` draws no border on a shape; a banner or a box keeps its default `#` frame. `with <name> border`
is read too, but `border <name>` is the form that avoids the cases listed in
[Known limitations](#known-limitations).

## Patterns and generated art

| Command | Result |
|---|---|
| `generate a gradient` | A diagonal character gradient of a fixed size |
| `make a checkerboard 8` | A checkerboard with 8 squares per side |
| `make random art`, `make a painting 20x10 color red` | A random composition; the size is a hint |
| `surprise me`, `make something interesting`, `something amazing` | A random composition in a random style |
| `make something minimal` | A plain shape |
| `create something complex` | A shape with a pattern and a decorated border |
| `create a geometric design` | A hexagon, pentagon, star or oval |
| `generate a nature scene` | A nature-themed drawing or an animal |
| `draw something abstract` (also `pattern`, `design`) | An abstract composition |

The animations (spinner and progress bar) are menu options, not commands.

## Emoji and animals

```
make an emoji
draw a sad emoji
draw a big cat color yellow
draw an animal
```

A random emoji is a large face made of a head, eyes, brows, a mouth and extras, with 13 moods. You can
ask for five of them by name: `happy`, `sad`, `angry`, `calm` and `sleepy`. `face`, `smiley` and
`smile` mean the same as `emoji`.

Cat, dog, rabbit, bear, fish, penguin, owl, crow and raven have their own drawings. Many other animal
names (`lion`, `eagle`, `frog`) are recognized and get a similar or random drawing, with a note saying
so. `an animal` or `a creature` picks one at random, as a coin, a framed portrait or a themed scene
(meadow, rain, snow, beach, space, forest). Add `big`, `large`, `huge` or `giant` for a more detailed
drawing of a named animal.

## Moods

A mood word anywhere in a command picks a default color, unless you give a color yourself.

| Mood | Words | Color |
|---|---|---|
| happy | `happy`, `joyful`, `cheerful` | yellow |
| sad | `sad`, `unhappy`, `gloomy` | blue |
| angry | `angry`, `mad`, `furious` | red |
| calm | `calm`, `peaceful`, `relaxed` | green |
| sleepy | `sleepy`, `tired`, `drowsy` | cyan |

Teach your own words with `teach <word> as <mood>`, in intelligent mode or as a direct command:

```bash
ascii-art-generator "teach ecstatic as happy"
ascii-art-generator "draw an ecstatic heart"
```

Taught words are saved in `~/.config/ascii_generator/learned_words.json`. `teach` only adds words to
the five moods above; [ADR 0001](adr/0001-taught-mood-synonyms.md) explains why.

## Image to ASCII

Converts a picture (PNG, JPG and other formats Pillow reads) using a brightness ramp. It needs
[Pillow](installation.md#requirements).

```
convert image /path/to/photo.png
convert image /path/to/photo.png width 80 color
convert image /path/to/photo.png width 100 auto edges braille
```

Options go after the path, in any order:

| Option | Effect |
|---|---|
| `width N` | Width in characters (default 100) |
| `color` | 24-bit color per character |
| `invert` | Swap light and dark |
| `auto` | Stretch the contrast automatically |
| `contrast N` | Contrast factor; 1 leaves it unchanged |
| `gamma N` | Above 1 brightens the midtones, below 1 darkens them |
| `dither` | Smoother shading |
| `edges` | Emphasize outlines |
| `ramp NAME` | Character set: `standard` (default), `detailed` or `blocks` |
| `braille` | Draw with Braille dots, about eight times the detail. Always dithered; ignores `ramp` |
| `crop L T W H` | Convert only a region: left, top, width, height, in percent |

A picture is at most 400 lines tall, so a very tall image or a thin crop comes out narrower than the
width you asked for, with its proportions kept. Transparent areas are drawn as white. An option with a
bad value, such as `gamma -1`, is reported.

## Known limitations

Commands:

- The drawing character cannot be chosen in a command: `draw a rectangle 10x5 with *` draws with `#`.
  The menu asks for it.
- Border words before the shape are ignored: `draw a double heart` draws no border. `random`, `gradient`
  and `checkerboard` before a shape are read as the drawing itself.
- A fill or font that does not exist is ignored without a message, and so is a part of a joined command
  that is not understood: `draw a heart and blah` draws the heart.
- `help`, `show examples`, `spinner` and `show a progress bar` work from the menu only.
- `teach` cannot create a new mood or a new visual effect.

Text, banners and boxes:

- After `and` or a comma, a word that is also a shape starts a new command: `write sun and star` writes
  `SUN` and draws a star.
- Every other word up to a style keyword is part of the text: `write HELLO in ASCII` draws
  `HELLO IN ASCII`.
- Without the word `color`, a color list is split like two commands: `a red and blue heart` and
  `a heart red and blue` keep only one color.
- A one-word banner or box text of `A`, `AN` or `THE` followed by a keyword is lost, and so is text
  that comes after `with <style> border`.
- `with dotted fill` and `<style> border` without `with` end up in the text of a banner or box.

Styles and patterns:

- `generate a gradient` ignores any size.
- A bare `hollow` does nothing; use `empty` or `style hollow`.
- A border name after `style` does nothing: use `border <name>`.

Display:

- No GIF animations. Braille output needs a font with Braille glyphs.
- The menu animation needs an interactive terminal at least 66 columns wide, and it only animates the
  lines still visible. The banner and menu fit in about 24 rows at 69 columns or more (3 menu columns)
  and about 29 rows at 66 to 68 columns (2 columns). Otherwise the banner is static.

Browser version:

- Sizes above 300 are refused, so a typo cannot freeze the tab. The Image tab keeps the width between
  10 and 200 columns; the terminal has no such cap.
- **Copy link** only reproduces a Draw command. An image exists only in your tab, so a link cannot
  carry it, and a `?cmd=` link always opens Draw.
