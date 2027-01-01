# Roadmap

Ideas for what could come next. There are no dates, and nothing here is a promise. If one of these matters to you, or you have a different idea, open an issue.

## Braille art

By default the drawings are made of ASCII characters. A Braille character packs a grid of 2 by 4 dots into one cell, which is enough for shading and a lot more detail, the way many image-to-text converters work. It would come in three steps, and each one is useful alone:

1. ~~A Braille mode for `convert image`, with dithering, so a photo turns into a shaded picture.~~ A first version is done (`convert image <path> braille`). Shapes have it too: `style braille` and `style shaded`. Still open: testing on Windows terminals.
2. A small pixel drawing engine with shading, used first for emoji faces. The engine exists (`pixel_canvas.py`) and the shapes use it; the faces are next.
3. The animals redrawn on that engine.

Braille is Unicode and not ASCII, and it needs a font that has the Braille glyphs, so it would be opt-in (something like `style braille`) and the classic ASCII output would stay the default. It also needs testing on Windows terminals.

## Sharing to WhatsApp and Telegram

Pasting ASCII art into a chat app as text often breaks it: the font is proportional, long lines wrap on a phone, and the colors are lost. Wrapping the text in a monospace block was tried and dropped, because it still wraps on a phone screen and cannot carry color.

The browser version now has a **Copy as image** button that copies the drawing as a PNG, which keeps the colors and the shape on any screen. What is left:

- The same from the terminal: a way to save a drawing as a PNG.
- A share button on phones that opens the system share sheet, so the picture goes straight to a chat app.

## ASCII animation

The terminal output is static apart from the spinner and the progress bar. The idea is to animate the art itself:

- Frame-based animations for the existing shapes and animals, such as a blinking face, a beating heart or a spinning star.
- A `play` command with options for speed and loop count.
- Export to an animated format for sharing, such as a GIF, which the project does not support today (see the known limitations).
- The same animations in the web version.

## A more dynamic text block

Text to ASCII works, but the result is fixed once it is drawn. Ideas to make it more dynamic:

- Per-word and per-letter colors, and gradients across the text.
- Alignment (left, center, right) and a fixed output width, with automatic wrapping of long text.
- Multi-line text with a mix of fonts in the same block.
- Animated text effects, such as typewriter, wave or rainbow cycling.
- Text inside shapes and boxes, with the text fitted to the shape.

## Better image to ASCII

`convert image` maps brightness to a character ramp. It could produce better pictures:

- ~~Contrast and gamma controls, plus automatic contrast stretching.~~ Done.
- ~~Edge detection, so outlines stay sharp.~~ A first version is done (`edges`), with a median pass and blur to ignore fine texture; it is still weak on low-contrast photos.
- ~~Dithering (Floyd-Steinberg) for smoother shading.~~ Done.
- Aspect-ratio correction per font. The `ramp NAME` option already picks the character ramp.
- Better color handling, with palette reduction for terminals that lack 24-bit color.
- Support for animated images (see the ASCII animation section).
- The Braille mode described above is the other half of this work.

## Smaller fixes

- ~~A color list on a single shape, as in `make a rectangle with color red and blue`, is read as two commands and the second color is dropped.~~ Done: the colors cycle one per line. A list without the `color` keyword (`a red and blue heart`) still keeps only the last color. See the known limitations in [docs/usage.md](docs/usage.md#known-limitations). The variant with the color after the shape (`draw a heart red and blue`) keeps only the first color.
- ~~Border styles are split across two code paths that each know only part of the names the parser accepts: `wavy`, `light`, `star` and `plus` did nothing on a shape, and `fancy`, `rounded`, `dotted`, `thick`, `3d`, `shadow` and `double_line` fell back to the `#` frame on a banner or a box.~~ Done: all 16 styles work on shapes, banners and boxes, and `make test` fails if the parser accepts a style that nothing draws.
- ~~In `with dotted border`, `with plus border`, `with cross border` and `with shadow border` the word was read as a fill or a font, not as a border.~~ Done.
- `double` is drawn differently on a banner and on a shape: a banner uses `=` rows with `||` sides, a shape only `=` rows. The same goes for `simple`, `dashed` and `bold`, which both `BORDER_CHARS` and `apply_border` define. The banner's `double` is also uneven: with `width 20` the top row is 20 columns and the side rows 22, because the sides are two characters wide.
- A one-word banner or box text of `A`, `AN` or `THE` followed by a keyword is lost: `make a banner A with color red` falls back to the default text, because a leading article is skipped whenever anything follows it.
- Fill patterns, `style braille` and `style shaded` are ignored on banners and boxes; only shapes support them. `make a banner hello style dotted` prints the plain banner.
- The `<style> border` form needs a leading `with`. Without it `dotted`, `plus`, `cross` and `shadow` are read as a fill or a font on a shape, and on a banner or box the style name ends up in the text: `make a banner hello double border` gives the text `HELLO DOUBLE`.
- ~~`box hello with border simple` and `box hello with border star` draw a shape instead of a box, because both words are also shape names.~~ Done.
- A bare `hollow` does nothing: `draw a heart hollow` draws the solid heart, while `empty` and `style hollow` draw the outline.
- The text of a banner or box is lost when it comes after a `with <style> border`: `make a banner with light border hello` falls back to the default text.
- On a banner or box, `with dotted fill` ends up in the text (`make a banner hello with dotted fill` gives `HELLO WITH DOTTED`), while on a shape it is read as a fill.
- `with double line border` is read as `double`, and on a banner or box the words stay in the text (`HELLO WITH DOUBLE LINE`). `double_line` and `double-line` work.
- A border name after `style` is read as an unknown fill and does nothing: `draw a heart style wavy` draws the plain heart. Only `border <name>` and `with <name> border` draw a frame.
- `generate_gradient_fill` in `ascii_art.py` is never called: no command or fill pattern uses it. Remove it or wire it up.
- `help`, `show examples`, `spinner` and `show a progress bar` work from the menu but not as intelligent-mode commands, although the built-in help text lists two of them.
- `bright_*` colors work only after the `color` keyword, not before the shape (`draw a bright_red heart`).
- The drawing character cannot be chosen in a command: `draw a rectangle 10x5 with *` draws with `#`. `extract_char` in `cli.py` is never called.
- `generate a gradient` ignores its size: the parser stores `size`, and the gradient reads `width` and `height`.
- `write HELLO in ASCII` draws `HELLO IN ASCII`, although the built-in help and the "Could not understand" suggestions offer that form.
- ~~`and` or a comma in a text drops what follows: `write hello, world` draws only `HELLO`.~~ Done. A shape name after `and` still starts a new command (`write sun and star`).
- ~~Fill words before the shape are ignored: `draw a dotted heart`, `draw a hollow rectangle 10x5`.~~ Done.
- An unknown fill or font is ignored without a message, and so is a part of a compound command that is not understood (`draw a heart and blah`). ~~An unknown color is ignored too, and a command that is not understood exits with status 0.~~ Done.
- `color light blue` gives plain blue; only `light_blue` and `lightblue` work.
- `--size`, `--width`, `--height` and `--radius` become part of the text with `write`, and `--color` with `convert image` becomes part of the file path.
