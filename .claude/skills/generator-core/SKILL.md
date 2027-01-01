---
name: generator-core
description: Conventions and known pitfalls for changing the ASCII Art Generator's core code (ascii_art_generator/ascii_art.py, cli.py, smart_generator.py, main.py). Load before adding or editing a shape, pattern, or the ENCommandParser.
---

# Generator core — conventions & pitfalls

The regression suite is in `tests/` (`make pytest`), but it does not cover
everything, and the project's history includes several subtle bugs caused by
the same two or three mistakes. Read this before touching `ascii_art_generator/`.

## Architecture

- `ascii_art.py` — base shapes/fonts/patterns/banners/animations. Most
  functions return a single `'\n'`-joined `str`.
- `smart_generator.py` — advanced shapes (star, hexagon, oval, arrow,
  pentagon, butterfly, flower), 32 fill patterns, 16 border styles, and
  `smart_gen` random generation. Its own shape functions return `List[str]`.
- `cli.py` — `ENCommandParser` (the ONLY command parser wired into the app —
  `ASCIIArtCLI.__init__` instantiates it directly) plus `ASCIIArtCLI`/`Menu`.
- `image_art.py` — `image_to_ascii()`, converting an image file to ASCII via
  a brightness ramp. The one module with a third-party dependency (Pillow) —
  see "No external dependencies" below. The `from PIL import Image` is
  deferred inside the function itself, so a missing Pillow install only
  breaks image conversion, not the rest of the CLI.

## The #1 pitfall: `str` vs `List[str]`

`ascii_art.py` functions return `str`; `smart_generator.py` functions return
`List[str]`. Anything in `smart_generator.py` that consumes a shape
function's output (fill/border/color application, `_generate_shape`,
`_generate_advanced_shape`, `_generate_random_pattern`,
`_generate_combination_art`, ...) MUST call `_normalize_lines(art)` right
after invoking the shape function, before treating the result as a list of
lines. Iterating a `str` yields characters, not lines — this silently
corrupts output into one character per line, and was the root cause of a
real bug where every `smart`/`surprise`/`geometric`/`nature` command was
broken.

## Editing `ENCommandParser` (cli.py)

- `SHAPE_SYNONYMS` is a plain dict literal — a duplicate key silently
  **replaces** the earlier one instead of merging. Grep for a word across
  the whole dict before adding it as a new synonym.
- Compound commands (`"X and Y"`) go through `_split_compound_command` →
  `_parse_single_command` per part. Always derive numbers/params from the
  individual part string, never from the original full command — mixing
  them was the root cause of a real "second shape steals the first shape's
  number" bug.
- After a text command, a part is a new command only if `_starts_command`
  says so (a verb, or a shape after nothing but adjectives); otherwise it goes
  back into the text with its separator. A new shape synonym that is also a
  common word therefore cuts texts such as `write love and <word>`.
- `shape_to_command` maps the canonical shape key to the `command` name used
  by `ASCIIArtCLI.execute_parsed_command`'s `command_mapping`. If you add a
  shape, both dicts need an entry, and `command_mapping`/`render_shape` in
  `cli.py` needs to know how to call its generator function (positional
  args, in the exact order the function expects).
- The "Build params with numbers" block in `_parse_single_command` decides
  which `final_params` key (`width`/`height`, `radius`, or `size`) a bare
  number goes into, based on `command_name`. This key MUST match what
  `execute_parsed_command`'s `command_mapping` reads via `params.get(...)`
  for that shape, or the number is silently dropped (this happened to
  `spiral`: numbers were stored under `radius` but read from `size`).

## Words that mean two things

`dotted`, `plus` and `cross` are borders and fills, `shadow` is a border and a
font, `star`, `box` and `simple` are borders and shapes, and `light` is a
border and the start of the color `light blue`. Any of them can also be a word
of a banner or box text. A new rule that claims one of these words (a
`token in self.border_to_key` test, a new stop word in the text loop) changes
what the other meanings do. What the parser does today, and must keep doing:

- `<style> border` is a border only after `with` (`_is_postfix_border`), and
  not when a border style follows `border` (`dotted border double` is a fill
  and a border). `box first light border fancy` keeps `LIGHT` in the text.
- `light <color>` is a color, unless `border`/`edge` comes right after it.
- On a shape, a bare `wavy`, `light`, `star` or `plus` is not a frame; it
  needs `border` or `edge` in the command. A `box` that becomes a rectangle
  (`draw a box 10x5`) follows the shape rule.
- `with shadow border` on text sets the font too, because text art reads only
  the font.

`make test` has end-to-end checks for these. When you change border parsing,
add the command that broke to the "Border parsing tests" line of the
Makefile, run `pitfall-reviewer` (pattern 7) and compare against the base
with `git archive`, since this class of bug does not show in a code read.

## Adding a new shape/style — checklist

1. Implement the generator function in `ascii_art.py` (base) or
   `smart_generator.py` (advanced/pattern). Pick `str` vs `List[str]`
   consistent with that file's existing convention, and normalize at every
   call site per the pitfall above.
2. Register synonyms in `ENCommandParser.SHAPE_SYNONYMS`.
3. Map the canonical key in `shape_to_command`; add/adjust the
   number→param-key logic in the "Build params with numbers" block.
4. Wire it into `ASCIIArtCLI.execute_parsed_command`'s `command_mapping`
   (and `render_shape`'s `shape_func` dict, if it's a plain shape).
5. Update `.claude/skills/ascii-art/SKILL.md` with the new entry.
6. **Run the `generator-test-battery`** before considering the change
   done, and add a case to `tests/` for what you changed. Either invoke the
   `generator-test-battery` skill directly (inline, if you want to fix
   anything it finds yourself) or delegate to the `generator-tester`
   subagent (isolated context, returns a plain pass/fail report — use this
   when you just want confirmation without spending main-conversation
   context on the run).
7. Before committing, consider the other audit subagents: `pitfall-reviewer`
   (reviews the diff for this project's 7 recurring bug patterns — cheap,
   worth running on most changes), `shape-coverage-auditor` (exhaustive
   reachability sweep across every synonym — worth it after adding several
   shapes or before a release), and `docs-sync-auditor` (catches drift
   between the docs and the code — worth it before publishing).

## No external dependencies (two deliberate exceptions)

Standard library only. Don't add a third-party package without a clear,
explicit reason.

The one exception: `image_art.py` depends on Pillow, added deliberately to
support converting a real image file (PNG/JPG/...) to ASCII art — decoding
those formats isn't practical in pure stdlib. It's declared in
`requirements.txt` (installed via `make install`) and isolated to that one
module; nothing else in the package imports Pillow. The second exception: `text_to_ascii()` in `ascii_art.py` renders through
pyfiglet (FIGlet fonts) when it's importable — deferred import inside
`_figlet_to_ascii()`, falling back to the built-in `FONTS` when it isn't
(see `docs/adr/0002-figlet-fonts-via-pyfiglet.md`). Consequence for callers:
text art height is no longer a fixed 5 lines and a `font` value may be a
FIGlet-only name not present in `FONTS` — never index `FONTS[font]`
directly outside `text_to_ascii()`.

If you're tempted to add another third-party dependency elsewhere, that's a
sign to reconsider, not a precedent to follow.
