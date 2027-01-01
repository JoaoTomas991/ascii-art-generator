"""
Command Line Interface for ASCII Art Generator
"""

import itertools
import re
import shutil
import sys
import time
from typing import Callable, Dict, Any, Optional, Tuple, List

from .ascii_art import (
    text_to_ascii, draw_rectangle, draw_triangle, draw_circle,
    draw_heart, draw_diamond, generate_gradient, generate_checkerboard,
    generate_spiral, generate_tree,
    random_animal, random_emoji, create_banner, create_box,
    get_available_fonts, spinner_animation, progress_bar,
    get_border_chars, BORDER_CHARS, get_fill_style_pattern,
    get_animal_art, KNOWN_ANIMAL_WORDS
)
from .smart_generator import (
    smart_gen, apply_fill_pattern, apply_border, border_overhead, mask_fill_pattern,
    draw_star, draw_hexagon, draw_oval, draw_arrow, draw_pentagon,
    draw_butterfly, draw_flower, get_available_fill_patterns,
    get_available_border_styles, get_available_shapes
)
from .emoji_art import emoji_face, emoji_color, MOOD_FACES
from .pixel_canvas import braille_art
from .image_art import image_to_ascii
from .learned_words import load_learned_moods, save_learned_mood
from .console import enable_utf8_output
from .intro import show_intro, banner_lines, LiveLines, WIDTH


def setup_console() -> None:
    """Make Windows consoles render ANSI colors and Unicode output (no-op elsewhere).

    Legacy Windows consoles (cmd.exe, older PowerShell hosts) print raw
    escape codes unless virtual terminal processing is switched on, and
    redirected output defaults to the ANSI code page, which can't encode
    the Unicode emojis/box characters this generator prints.
    """
    if sys.platform != 'win32':
        return
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding='utf-8')
        except (AttributeError, ValueError):
            pass
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        enable_virtual_terminal_processing = 0x0004
        for std_handle in (-11, -12):  # STD_OUTPUT_HANDLE, STD_ERROR_HANDLE
            handle = kernel32.GetStdHandle(std_handle)
            mode = ctypes.c_uint32()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | enable_virtual_terminal_processing)
    except (AttributeError, OSError):
        pass


class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


# Cycle used by the 'rainbow'/'multicolor' color, one shade per line of art.
RAINBOW_COLORS = ['red', 'yellow', 'green', 'cyan', 'blue', 'magenta']


class Menu:
    """Interactive menu system."""
    
    def __init__(self, title: str = "ASCII Art Generator"):
        self.title = title
        self.items: Dict[str, Dict[str, Any]] = {}
        self.exit_option = ('q', 'Quit')
    
    def add_item(self, key: str, label: str, action: Callable,
                 description: str = "", category: str = "Main") -> None:
        self.items[key] = {
            'key': key, 'label': label, 'action': action,
            'description': description, 'category': category
        }
    
    def display(self) -> List[Tuple[int, str]]:
        """Display the menu; return the (line index, text) of the animatable header lines."""
        # Same banner as the intro: the logo and the subtitle animate, the rules stay magenta.
        logo, frame = banner_lines()
        out = [f"{Colors.BOLD}{Colors.HEADER}{line}{Colors.ENDC}" for line in logo + frame]
        live = [(j, line) for j, line in enumerate(logo)]
        live.append((len(logo) + 1, frame[1]))      # the 'A R T   G E N E R A T O R' subtitle
        
        # One block per category, laid out in as many columns as the terminal
        # fits, so the whole menu (and with it the banner) stays on screen.
        categories: Dict[str, List[Tuple[str, str]]] = {}
        for key, item in sorted(self.items.items()):
            categories.setdefault(item['category'], []).append(
                (f"{Colors.OKGREEN}[{key}]{Colors.ENDC} {item['label']}", f"[{key}] {item['label']}"))
        main = categories.setdefault('Main', [])
        main.append((f"{Colors.WARNING}[{self.exit_option[0]}]{Colors.ENDC} {self.exit_option[1]}",
                     f"[{self.exit_option[0]}] {self.exit_option[1]}"))

        blocks = []   # each block: list of (coloured, plain) lines
        for category, entries in categories.items():
            blocks.append([(f"{Colors.OKBLUE}{category}{Colors.ENDC}", category)] + entries)

        col_w = max(len(plain) for block in blocks for _, plain in block) + 3
        ncols = max(1, min(3, shutil.get_terminal_size((80, 24)).columns // col_w))
        def column_height(assigned: List[List[Tuple[str, str]]]) -> int:
            return sum(len(b) for b in assigned) + max(0, len(assigned) - 1)

        # Pick the block-to-column assignment with the shortest tallest column
        # (ties keep the earliest blocks in the leftmost columns); blocks keep
        # their order inside a column. Few blocks, so trying them all is cheap;
        # a menu with many more categories just fills the shortest column.
        if len(blocks) <= 9:
            assignment = min(
                itertools.product(range(ncols), repeat=len(blocks)),
                key=lambda choice: (
                    max(column_height([b for b, c in zip(blocks, choice) if c == col])
                        for col in range(ncols)),
                    choice))
        else:
            heights = [0] * ncols
            assignment = []
            for block in blocks:
                col = heights.index(min(heights))
                heights[col] += len(block) + 1
                assignment.append(col)

        columns: List[List[Tuple[str, str]]] = [[] for _ in range(ncols)]
        for block, col in zip(blocks, assignment):
            if columns[col]:
                columns[col].append(('', ''))
            columns[col].extend(block)

        for row in range(max(len(col) for col in columns)):
            cells = []
            for col in columns:
                colored, plain = col[row] if row < len(col) else ('', '')
                cells.append(colored + ' ' * (col_w - len(plain)))
            out.append(''.join(cells).rstrip())
        out.append('')
        print('\n'.join(out))
        self._printed_lines = len(out)
        self._max_width = max(len(re.sub(r'\x1b\[[0-9;]*m', '', line)) for line in out)
        return live

    def run(self) -> None:
        """Run the menu loop."""
        if sys.stdin is None:    # stdin closed (`<&-`): input() would raise RuntimeError
            print(f"{Colors.WARNING}No input available (stdin is closed).{Colors.ENDC}")
            return
        while True:
            live = self.display()
            # Rainbow rule right above the prompt; it stays on screen even when
            # the menu is taller than the terminal and the header has scrolled off.
            wave = '━' * WIDTH
            print(f"{Colors.BOLD}{Colors.HEADER}{wave}{Colors.ENDC}")
            below = self._printed_lines + 1       # lines printed since the menu began
            targets = [(below - idx, text) for idx, text in live] + [(1, wave)]
            try:
                with LiveLines(targets, min_cols=self._max_width):
                    choice = input(f"{Colors.BOLD}Enter your choice: {Colors.ENDC}").strip()
            except EOFError:
                print(f"\n{Colors.OKGREEN}Goodbye!{Colors.ENDC}")
                break
            
            if choice.lower() == self.exit_option[0].lower():
                print(f"\n{Colors.OKGREEN}Goodbye!{Colors.ENDC}")
                break
            
            if choice in self.items:
                try:
                    self.items[choice]['action']()
                    input(f"\n{Colors.WARNING}Press Enter to continue...{Colors.ENDC}")
                except EOFError:
                    print(f"\n{Colors.OKGREEN}Goodbye!{Colors.ENDC}")
                    break
                except Exception as e:
                    print(f"{Colors.FAIL}Error: {e}{Colors.ENDC}")
                    time.sleep(2)
            else:
                print(f"{Colors.FAIL}Invalid choice.{Colors.ENDC}")
                time.sleep(1)


class ENCommandParser:
    """Parser for English natural language commands."""
    
    # Action verbs
    ACTION_VERBS = {
        'draw', 'drawing', 'drew',
        'make', 'makes', 'made', 'create', 'creates', 'created', 'build', 'builds', 'built',
        'write', 'writes', 'wrote', 'type', 'types', 'typed', 'print', 'prints', 'printed',
        'show', 'shows', 'showed', 'display', 'displays', 'displayed',
        'generate', 'generates', 'generated', 'produce', 'produces', 'produced',
        'convert', 'converts', 'converted', 'transform', 'transforms', 'transformed'
    }
    
    # Synonyms for shapes
    SHAPE_SYNONYMS = {
        # Basic shapes
        'rectangle': ['rectangle', 'rect', 'square'],
        'triangle': ['triangle', 'tri', 'pyramid'],
        'circle': ['circle', 'circ', 'ball', 'wheel'],
        'heart': ['heart'],
        'diamond': ['diamond', 'rhombus'],
        'tree': ['tree', 'christmas', 'pine'],
        'star': ['star'],
        'hexagon': ['hexagon', 'hex'],
        'oval': ['oval', 'ellipse'],
        'arrow': ['arrow'],
        'pentagon': ['pentagon'],
        'butterfly': ['butterfly'],
        'flower': ['flower'],
        'spiral': ['spiral', 'snail', 'volute'],
        # Patterns
        'gradient': ['gradient', 'degrade'],
        'checkerboard': ['checkerboard', 'chessboard'],
        'random': ['random'],
        # Random
        'emoji': ['emoji', 'emoticon', 'face', 'smiley', 'smile'],
        # 'animal'/'creature' pick a fully random animal; every other word
        # here names one specific animal and is recognized even when it has
        # no bespoke drawing of its own - see get_animal_art in ascii_art.py
        # for the fallback that picks a plausible substitute in that case.
        'animal': ['animal', 'creature'] + KNOWN_ANIMAL_WORDS,
        # Text
        'text': ['text', 'word', 'phrase', 'letter', 'name'],
        'banner': ['banner'],
        'box': ['box'],
        # Smart commands
        'smart': ['smart', 'surprise', 'surprise me', 'random art', 'interesting', 'amazing'],
        'minimal': ['minimal', 'simple', 'clean'],
        'complex': ['complex', 'detailed', 'elaborate'],
        'geometric': ['geometric', 'geometry'],
        'nature': ['nature'],
        'abstract': ['abstract', 'art', 'painting', 'pattern', 'design'],
    }
    
    # Direction synonyms for triangle
    DIRECTION_SYNONYMS = {
        'up': ['up', 'upward'],
        'down': ['down', 'downward'],
        'left': ['left'],
        'right': ['right'],
    }
    
    # Special parameters
    SPECIAL_PARAMS = {
        'filled': ['filled', 'full', 'solid', 'yes'],
        'empty': ['empty', 'hollow', 'no'],
    }
    
    # Combination words for compound commands
    COMBINATION_WORDS = {
        'and', 'with', 'also', 'plus', 'then',
        'comma'
    }
    
    # Size adjectives that ask for the bigger animal drawings (ANIMALS_BIG)
    BIG_WORDS = {'big', 'large', 'huge', 'giant'}

    # Commands that draw a shape a fill pattern can be applied to
    FILLABLE_COMMANDS = {
        'rectangle', 'triangle', 'circle', 'heart', 'diamond', 'tree', 'star', 'hexagon',
        'oval', 'arrow', 'pentagon', 'butterfly', 'flower', 'spiral',
    }

    # Words that end the run of adjectives before a shape ("stars on a heart",
    # "a dotted border heart")
    NOT_ADJECTIVES = {
        'a', 'an', 'the', 'border', 'edge', 'with', 'on', 'in', 'of', 'to', 'at', 'for', 'from',
        'as', 'like', 'near', 'around', 'inside', 'under', 'over', 'behind', 'and',
    }

    # Fill words that mean something else before a shape: the 'x' of "10 x 5",
    # and the orientation of "a horizontal arrow"
    NOT_A_FILL_BEFORE_SHAPE = {'x', 'horizontal', 'vertical', 'diagonal'}

    # Font synonyms
    FONT_SYNONYMS = {
        'small': ['small', 'tiny'],
        'block': ['block'],
        'banner': ['banner'],
        'shadow': ['shadow']
    }
    
    # Color synonyms
    COLOR_SYNONYMS = {
        'red': ['red', 'crimson', 'ruby'],
        'green': ['green', 'emerald'],
        'blue': ['blue', 'azure', 'cobalt'],
        'yellow': ['yellow', 'gold', 'amber'],
        'cyan': ['cyan', 'turquoise'],
        'magenta': ['magenta', 'purple', 'violet'],
        'white': ['white'],
        'black': ['black'],
        'light_red': ['light_red', 'lightred', 'pink'],
        'light_green': ['light_green', 'lightgreen'],
        'light_blue': ['light_blue', 'lightblue'],
        'light_yellow': ['light_yellow', 'lightyellow'],
        'light_cyan': ['light_cyan', 'lightcyan'],
        'light_magenta': ['light_magenta', 'lightmagenta'],
        'rainbow': ['rainbow', 'multicolor', 'multicolour'],
    }

    # Mood synonyms (built-in). Teachable via the "teach <word> as <mood>"
    # command in intelligent mode; learned synonyms persist across sessions
    # (see learned_words.py).
    MOOD_SYNONYMS = {
        'happy': ['happy', 'joyful', 'cheerful'],
        'sad': ['sad', 'unhappy', 'gloomy'],
        'angry': ['angry', 'mad', 'furious'],
        'calm': ['calm', 'peaceful', 'relaxed'],
        'sleepy': ['sleepy', 'tired', 'drowsy'],
    }

    # Default visual effect for each mood, applied only when the user
    # hasn't already specified that parameter explicitly.
    MOOD_EFFECTS = {
        'happy': {'color': 'yellow'},
        'sad': {'color': 'blue'},
        'angry': {'color': 'red'},
        'calm': {'color': 'green'},
        'sleepy': {'color': 'cyan'},
    }

    # Fill pattern synonyms
    FILL_PATTERN_SYNONYMS = {
        'solid': ['solid', 'filled', 'full'],
        'empty': ['empty', 'hollow'],
        'dotted': ['dotted'],
        'striped': ['striped', 'stripes'],
        'horizontal_stripes': ['horizontal_stripes', 'horizontal', 'h_stripes'],
        'vertical_stripes': ['vertical_stripes', 'vertical', 'v_stripes'],
        'crosshatch': ['crosshatch', 'hatched'],
        'cross': ['cross'],
        'diagonal': ['diagonal'],
        'anti_diagonal': ['anti_diagonal', 'anti-diagonal'],
        'x_pattern': ['x_pattern', 'x-pattern', 'x'],
        'grid': ['grid'],
        'checkerboard': ['checkerboard', 'chessboard'],
        'dense_checkerboard': ['dense_checkerboard', 'dense-checkerboard'],
        'random': ['random'],
        'sparse_random': ['sparse_random', 'sparse-random'],
        'dense_random': ['dense_random', 'dense-random'],
        'dots': ['dots'],
        'stars': ['stars'],
        'plus_signs': ['plus_signs', 'plus-signs', 'pluses', 'plus'],
        'mixed': ['mixed'],
        'left_gradient': ['left_gradient', 'left-gradient', 'gradient'],
        'right_gradient': ['right_gradient', 'right-gradient'],
        'top_gradient': ['top_gradient', 'top-gradient'],
        'bottom_gradient': ['bottom_gradient', 'bottom-gradient'],
        'center_gradient': ['center_gradient', 'center-gradient'],
        'dense_gradient': ['dense_gradient', 'dense-gradient'],
        'spiral_pattern': ['spiral_pattern', 'spiral-pattern'],
        'concentric': ['concentric'],
        'wave': ['wave'],
        'zigzag': ['zigzag'],
        'honeycomb': ['honeycomb'],
        # Not fill patterns: these redraw the whole shape in Braille dots
        # (see pixel_canvas.py and _apply_style_to_art).
        'braille': ['braille'],
        'shaded': ['shaded', 'shading'],
    }
    
    # Border style synonyms
    BORDER_STYLE_SYNONYMS = {
        'simple': ['simple', 'normal'],
        'double': ['double'],
        'dashed': ['dashed'],
        'dotted': ['dotted'],
        'wavy': ['wavy'],
        'bold': ['bold'],
        'light': ['light', 'thin'],
        'thick': ['thick'],
        'fancy': ['fancy', 'decorative'],
        'rounded': ['rounded', 'curved'],
        '3d': ['3d', 'three-d', 'threed'],
        'shadow': ['shadow'],
        'double_line': ['double_line', 'double-line', 'box'],
        'star': ['star'],
        'plus': ['plus', 'cross'],
    }
    
    def __init__(self):
        """Initialize the parser."""
        self.action_to_key = {}
        for action in self.ACTION_VERBS:
            self.action_to_key[action.lower()] = 'action'
        
        # Create reverse mappings for quick lookup
        self.shape_to_key = {}
        for key, synonyms in self.SHAPE_SYNONYMS.items():
            for syn in synonyms:
                self.shape_to_key[syn.lower()] = key
        
        self.direction_to_key = {}
        for key, synonyms in self.DIRECTION_SYNONYMS.items():
            for syn in synonyms:
                self.direction_to_key[syn.lower()] = key
        
        self.font_to_key = {}
        for key, synonyms in self.FONT_SYNONYMS.items():
            for syn in synonyms:
                self.font_to_key[syn.lower()] = key
        
        self.color_to_key = {}
        for key, synonyms in self.COLOR_SYNONYMS.items():
            for syn in synonyms:
                self.color_to_key[syn.lower()] = key
        
        self.fill_to_key = {}
        for key, synonyms in self.FILL_PATTERN_SYNONYMS.items():
            for syn in synonyms:
                self.fill_to_key[syn.lower()] = key
        
        self.border_to_key = {}
        for key, synonyms in self.BORDER_STYLE_SYNONYMS.items():
            for syn in synonyms:
                self.border_to_key[syn.lower()] = key

        self.mood_to_key = {}
        for key, synonyms in self.MOOD_SYNONYMS.items():
            for syn in synonyms:
                self.mood_to_key[syn.lower()] = key
        for word, canonical in load_learned_moods().items():
            if canonical in self.MOOD_SYNONYMS:
                self.mood_to_key[word.lower()] = canonical

    def teach_mood(self, word: str, canonical: str) -> bool:
        """Register a new mood synonym at runtime and persist it.

        Returns False (and does nothing) if `canonical` isn't a known mood.
        """
        word = word.lower().strip()
        canonical = canonical.lower().strip()
        if not word or canonical not in self.MOOD_SYNONYMS:
            return False
        self.mood_to_key[word] = canonical
        save_learned_mood(word, canonical)
        return True

    def _remove_accents(self, text: str) -> str:
        """Remove accents from text (not typically needed for English)."""
        return text
    
    def parse_command(self, command: str) -> Optional[Dict[str, Any]]:
        """Parse a natural language command and return structured data."""
        if not command or not command.strip():
            return None

        # Checked against the original (not lower-cased) command: a file
        # path is often case-sensitive, and the generic tokenizer below
        # lower-cases everything it sees.
        image_command = self._parse_image_command(command)
        if image_command:
            return image_command

        command_lower = command.lower().strip()

        # Check for intelligent mode exit commands
        if command_lower in ['menu', 'm', 'exit', 'quit', 'q', 'back']:
            return {'command': command_lower, 'action': command_lower}

        # Split compound commands ("a circle ... and a rectangle ...")
        parts = self._split_compound_command(command)
        if len(parts) > 1:
            parsed_parts = [p for p in (self._parse_single_command(part) for part in parts) if p]
            if parsed_parts:
                return {'command': 'compound', 'params': {}, 'compound': True, 'parts': parsed_parts}
            return None

        return self._parse_single_command(parts[0])

    def _parse_image_command(self, command: str) -> Optional[Dict[str, Any]]:
        """Parse 'convert image <path> [width N] [color] ...' style commands.

        Trailing options: width N, color, invert, auto, dither, contrast N,
        gamma N, ramp NAME, edges, braille, crop L T W H (percentages; see
        image_to_ascii), in any order.

        Kept separate from _parse_single_command's generic tokenizer
        because a file path must keep its original case and can contain
        characters (dots, slashes) that command word matching isn't meant
        to handle.
        """
        match = re.match(
            r'^\s*(?:convert\s+)?image(?:\s+to\s+ascii)?\s+(.+)$',
            command.strip(), re.IGNORECASE,
        )
        if not match:
            return None

        remainder = match.group(1).strip()

        options: Dict[str, Any] = {'width': 100, 'color': False}
        number = r'(\d+(?:\.\d+)?|\.\d+)'
        flags = {
            'color': (r'(?:with\s+)?colou?r', 'color'),
            'invert': (r'invert(?:ed)?', 'invert'),
            'auto': (r'auto(?:\s+contrast)?', 'auto_contrast'),
            'dither': (r'dither(?:ed|ing)?', 'dither'),
            'edges': (r'edges?', 'edges'),
            'braille': (r'(?:style\s+)?braille', 'braille'),
        }
        valued = {
            'width': (r'width\s+(\d+)', 'width', int),
            'contrast': (r'contrast\s+' + number, 'contrast', float),
            'gamma': (r'gamma\s+' + number, 'gamma', float),
            'ramp': (r'ramp\s+(\w+)', 'ramp', str.lower),
            'crop': (r'crop\s+' + r'\s+'.join([number] * 4), 'crop', None),
        }
        # How each valued option is written, for the message about a bad value.
        usage = {
            'width': 'width N (a whole number, such as width 80)',
            'contrast': 'contrast N (a number, such as contrast 1.5)',
            'gamma': 'gamma N (a number, such as gamma 0.8)',
            'ramp': 'ramp NAME (such as ramp blocks)',
            'crop': 'crop L T W H (four numbers in percent, such as crop 10 20 50 50)',
        }
        # Options are stripped from the end of the command in any order, so
        # whatever is left is the file path.
        while True:
            for pattern, key in flags.values():
                m = re.search(r'\s+' + pattern + r'\s*$', remainder, re.IGNORECASE)
                if m:
                    options[key] = True
                    remainder = remainder[:m.start()].strip()
                    break
            else:
                for pattern, key, cast in valued.values():
                    m = re.search(r'\s+' + pattern + r'\s*$', remainder, re.IGNORECASE)
                    if m:
                        options[key] = (tuple(float(g) for g in m.groups())
                                        if key == 'crop' else cast(m.group(1)))
                        remainder = remainder[:m.start()].strip()
                        break
                else:
                    break

        # A valued option that is still here has a value the patterns above
        # refused (gamma -1, crop with three numbers, ramp without a name).
        # Say so, rather than let it become part of a path that is "not found".
        # Only when a file name with an extension comes before it and no file
        # name comes after, so a path such as "my gamma photo.png" is left alone.
        leftovers = list(re.finditer(r'\s(' + '|'.join(valued) + r')\b', remainder, re.IGNORECASE))
        if leftovers:
            last = leftovers[-1]
            before, bad = remainder[:last.start()], remainder[last.start():].strip()
            has_file_before = re.search(r'\.\w{1,5}["\']?(?:\s|$)', before)
            has_file_after = re.search(r'[/\\]|\.[A-Za-z]\w*$', bad)
            if has_file_before and not has_file_after:
                return {
                    'raw': command,
                    'command': 'image_to_ascii',
                    'params': {'path': before.strip().strip('"\''),
                               'error': f"Invalid option '{bad}'. Expected: {usage[last.group(1).lower()]}"},
                }

        path = remainder.strip('"\'')
        if not path:
            return None

        return {
            'raw': command,
            'command': 'image_to_ascii',
            'params': {'path': path, **options},
        }

    # Words that introduce a parameter value.
    PARAM_KEYWORDS = {
        'color', 'colour', 'font', 'style', 'fill', 'filled', 'pattern',
        'border', 'edge', 'size', 'width', 'height', 'radius', 'base',
        'diameter', 'direction', 'dir', 'text',
    }

    @staticmethod
    def _add_color(params: Dict[str, Any], color: str) -> None:
        """Set the color, or extend it into a list ('red,blue') when one is already set.

        A list is cycled one color per line, like 'rainbow' (see _apply_color).
        """
        current = params.get('color')
        if not current:
            params['color'] = color
        elif color not in current.split(','):
            params['color'] = f'{current},{color}'

    # What joins two commands, or two values, or two words of a text.
    _SEPARATOR = re.compile(r'((?:\s*,\s*|(?<![^\s,])and(?![^\s,])\s*)+)', re.IGNORECASE)

    # Keywords that end the text of a "write" command.
    TEXT_STOP_WORDS = {'with', 'font', 'style', 'color', 'colour',
                       'fill', 'filled', 'pattern', 'border', 'edge'}

    # Keywords that end the text of a banner or a box. Not 'with': "box hello
    # with love" is all text (see _is_postfix_border for the exception).
    FRAMED_TEXT_STOP_WORDS = {'color', 'colour', 'font', 'style', 'fill', 'filled',
                              'pattern', 'border', 'edge', 'width', 'char', 'character'}

    # Verbs whose object is always text
    TEXT_VERBS = ('write', 'type', 'print', 'convert')

    def _split_compound_command(self, command: str) -> List[str]:
        """Split a compound command like 'X and Y' into individual command strings."""
        first, *rest = self._SEPARATOR.split(command)
        parts = [first.strip()] if first.strip() else []

        for separator, piece in zip(rest[::2], rest[1::2]):
            piece = piece.strip()
            if not parts:
                if piece:
                    parts.append(piece)
                continue
            previous = parts[-1]
            words = piece.lower().split()

            text_command = self._open_text_command(previous)
            if text_command:
                if self._ends_text(text_command, words):
                    # "write hello, color red": the separator is not text
                    parts[-1] = f'{previous} {piece}'
                    continue
                if not self._starts_command(piece):
                    # "write hello, world": the separator is part of the text
                    before = '' if separator.lstrip().startswith(',') else ' '
                    after = ' ' if separator.lower().endswith('and') else ''
                    parts[-1] = f'{previous}{before}{separator}{after}{piece}'.rstrip()
                    continue
            elif not piece:
                continue
            elif words[0] in self.PARAM_KEYWORDS:
                # Joins parameter values ("color red and style dotted"), not two shapes
                parts[-1] = f'{previous} {piece}'
                continue

            # "color red and blue" is one color list, not two commands. A part
            # that starts with a color name goes back to the part before it when
            # that one ends in a color list and this one only carries on with
            # colors and parameters ("blue style dotted" does; "blue heart" is a
            # second shape). The 'color' keyword is required, so text such as
            # "write RED and BLUE" is left alone.
            if self._continues_color_list(previous, piece):
                parts[-1] = f'{previous} {piece}'
            else:
                parts.append(piece)

        return parts or [command]

    def _open_text_command(self, part: str) -> Optional[str]:
        """The text command `part` is, if a word added to its end would be more text.

        "write hello" and "box hello" are open; "write hello color red" is not.
        """
        parsed = self._parse_single_command(part)
        if not parsed or parsed['command'] not in ('text_to_ascii', 'banner', 'box'):
            return None
        if 'text' not in parsed['params'] and part.lower().split()[-1] not in self.TEXT_VERBS:
            return None    # "make a banner and ...": no text to carry on
        probe = self._parse_single_command(f'{part} zq')
        if probe and probe['params'].get('text', '').endswith('ZQ'):
            return parsed['command']
        return None

    def _ends_text(self, text_command: str, words: List[str]) -> bool:
        """True when `words` start with a parameter, which ends the text before them."""
        if not words:
            return False
        if text_command == 'text_to_ascii':
            return words[0] in self.TEXT_STOP_WORDS
        if words[0] == 'with' and len(words) > 1:
            return words[1] in self.FRAMED_TEXT_STOP_WORDS or self._is_postfix_border(words, 1)
        return words[0] in self.FRAMED_TEXT_STOP_WORDS

    @staticmethod
    def _is_article(tokens: List[str], i: int) -> bool:
        """True for an 'a'/'an'/'the' that introduces the text and is not part of it.

        In "write A" and "write A and B" the word is the text itself.
        """
        return tokens[i] in ('a', 'an', 'the') and i + 1 < len(tokens) and tokens[i + 1] != 'and'

    def _starts_command(self, part: str) -> bool:
        """True when `part`, found after a text, is a new command and not more text.

        It has to start with a verb ("draw a heart") or name a shape right
        away, after nothing but an article and adjectives ("a red heart").
        """
        words = part.lower().split()
        while words and words[0] in ('then', 'also', 'now', 'next', 'please'):
            words.pop(0)
        if not words:
            return False
        if words[0] in self.ACTION_VERBS:
            return len(words) > 1 and self._parse_single_command(' '.join(words)) is not None
        for i, word in enumerate(words):
            key = self.shape_to_key.get(word)
            if word in ('art', 'painting', 'pattern', 'design'):
                return i > 0
            if word == 'surprise':
                return True
            if key in ('random', 'smart', 'minimal', 'complex', 'geometric', 'nature', 'abstract'):
                continue    # an adjective: "a simple heart", but "fast and simple" is text
            if key:
                return key != 'text'
            if not (word in ('a', 'an', 'the') or word in self.BIG_WORDS
                    or self._color_key(word) or word in self.mood_to_key
                    or word in self.fill_to_key or word in self.border_to_key
                    or word in self.font_to_key or re.fullmatch(r'\d+(x\d+)?|by', word)):
                return False
        return False

    def _continues_color_list(self, previous: str, part: str) -> bool:
        """True when `part` carries on a color list that `previous` ends with."""
        words = part.lower().split()
        if not words or not self._color_key(words[0]):
            return False
        before = previous.lower().split()
        keyword = max((i for i, word in enumerate(before) if word in ('color', 'colour')), default=-1)
        listed = before[keyword + 1:]
        if keyword < 0 or not listed or any(not self._color_key(word) for word in listed):
            return False
        rest = [word for word in words if not self._color_key(word)]
        while rest and rest[0] in ('with', 'in', 'using', 'and', 'a', 'an', 'the'):
            rest.pop(0)
        # What follows the colors must be a parameter ("style checkerboard",
        # "with border star": the value may happen to be a shape name), not a shape.
        if rest and rest[0] in self.PARAM_KEYWORDS:
            return True
        return self._parse_single_command(part) is None

    def _is_postfix_border(self, tokens: List[str], i: int) -> bool:
        """True if tokens[i:i+2] name a border postfix, as in "with dotted border".

        Only after "with" (and an optional article): in "first light border
        fancy" the word "light" is text. In "with dotted border double" the
        word "border" belongs to the style that follows it, unless that word
        starts a color ("with dotted border light blue").
        """
        if i + 1 >= len(tokens) or tokens[i] not in self.border_to_key \
                or tokens[i + 1] not in ('border', 'edge'):
            return False
        lead = i - 1
        if lead > 0 and tokens[lead] in ('a', 'an', 'the'):
            lead -= 1
        if lead < 0 or tokens[lead] != 'with':
            return False
        rest = tokens[i + 2:i + 4]
        if not rest or rest[0] not in self.border_to_key:
            return True
        return rest[0] == 'light' and len(rest) == 2 and self._color_key(rest[1]) is not None

    def _color_key(self, word: str) -> Optional[str]:
        """The color a word names, or None. Also the bright_*/light_* names, which have no synonyms."""
        if word in self.color_to_key:
            return self.color_to_key[word]
        if re.fullmatch(r'(?:bright|light)_(?:black|red|green|yellow|blue|magenta|cyan|white)', word):
            return word
        return None

    def _parse_single_command(self, command: str) -> Optional[Dict[str, Any]]:
        """Parse a single (non-compound) command."""
        command_lower = command.lower().strip()
        if not command_lower:
            return None

        # Extract numbers first (scoped to this part only)
        numbers = self.extract_numbers(command_lower)

        # Tokenize command
        tokens = command_lower.split()

        # Mood words are adjectives that typically come *before* the shape
        # ("happy dog", "a happy heart"), so scan all tokens regardless of
        # position - same idea as the number extraction above - rather than
        # only looking after the shape word like most other parameters.
        mood_key = next((self.mood_to_key[t] for t in tokens if t in self.mood_to_key), None)

        # Find action verb
        action = None
        action_idx = -1
        for i, token in enumerate(tokens):
            if token in self.ACTION_VERBS:
                action = token
                action_idx = i
                break

        if action is None:
            # Try to infer action from first token
            if tokens:
                action = tokens[0]
                action_idx = 0

        # Find shape/object
        shape = None
        shape_idx = -1
        shape_word = None  # literal token matched (e.g. "dog"), before synonym normalization

        # Text-oriented verbs always mean "the object is text", even if a
        # later word happens to coincide with a shape/font name (e.g. "write
        # HELLO with font banner" must not be read as drawing a banner).
        if action in self.TEXT_VERBS:
            shape = 'text'
            text_start = action_idx + 1
            if text_start < len(tokens):
                # Only treat a leading 'a'/'an'/'the' as an article to skip
                # when something follows it - otherwise a genuine one-word
                # payload that collides with an article ("write A") would
                # be swallowed and nothing would be left to capture.
                if self._is_article(tokens, text_start):
                    text_start += 1
                shape_idx = text_start

        # "banner i love my cat": without a verb the first word is the object,
        # and a shape name after it is part of the text.
        elif action_idx == 0 and action in ('banner', 'box'):
            shape = shape_word = action
            shape_idx = 0

        if shape is None and action_idx >= 0:
            # Look for shape in remaining tokens
            for i in range(action_idx + 1, len(tokens)):
                token = tokens[i]
                if token in self.shape_to_key:
                    shape = self.shape_to_key[token]
                    shape_word = token
                    shape_idx = i
                    break

                # Check for "a/an/the" prefix
                if i > 0 and tokens[i-1] in ['a', 'an', 'the']:
                    if token in self.shape_to_key:
                        shape = self.shape_to_key[token]
                        shape_word = token
                        shape_idx = i
                        break

        # If still no shape, try to find it differently
        if shape is None:
            for i, token in enumerate(tokens):
                if token in self.shape_to_key:
                    shape = self.shape_to_key[token]
                    shape_word = token
                    shape_idx = i
                    break
        
        # "random" is an adjective when it precedes what to draw: "a random
        # animal" / "a random emoji" must not be swallowed by plain random art.
        if shape == 'random':
            for token in tokens[shape_idx + 1:]:
                if self.shape_to_key.get(token) in ('animal', 'emoji'):
                    shape = self.shape_to_key[token]
                    shape_word = token
                    break

        # Extract parameters
        params = {}

        # True while reading the colors that follow the 'color' keyword
        # ("color red blue green"): only there do colors add up into a list.
        in_color_list = False

        if shape_idx >= 0 and shape_idx + 1 < len(tokens):
            # Get remaining tokens after shape
            remaining = tokens[shape_idx + 1:]
            
            i = 0
            while i < len(remaining):
                token = remaining[i]
                if in_color_list and not self._color_key(token):
                    in_color_list = False
                
                # Check for "with", "of", "in", "using" etc.
                if token in ['with', 'of', 'in', 'using', 'for', 'as']:
                    i += 1
                    continue
                
                # Check for parameters with values
                if i + 1 < len(remaining):
                    next_token = remaining[i + 1]
                    
                    # A border named before the word "border" ("with dotted
                    # border"): dotted, plus, cross and shadow are also fill or
                    # font words, which would otherwise win below.
                    if self._is_postfix_border(remaining, i):
                        params['border'] = self.border_to_key[token]
                        # Text art reads only the font: "write hi with shadow border"
                        if token in self.font_to_key:
                            params['font'] = self.font_to_key[token]
                        i += 2
                        continue

                    # Check for size/dimension parameters
                    elif token in ['size', 'width', 'height', 'radius', 'base', 'diameter']:
                        if next_token.isdigit():
                            params[token] = int(next_token)
                            i += 2
                            continue
                        else:
                            i += 1
                            continue
                    
                    # Check for color
                    elif token in ['color', 'colour']:
                        params['color'] = self.color_to_key.get(next_token, next_token)
                        # Only a real color starts a list: after "color light
                        # blue" or "color of red" the next color replaces the word.
                        in_color_list = self._color_key(next_token) is not None
                        i += 2
                        continue
                    
                    # Check for font
                    elif token == 'font':
                        if next_token in self.font_to_key:
                            params['font'] = self.font_to_key[next_token]
                        else:
                            params['font'] = next_token
                        i += 2
                        continue

                    # Check for fill style (e.g. "style dotted")
                    elif token in ['fill', 'filled', 'pattern', 'style']:
                        if next_token in self.fill_to_key:
                            params['fill'] = self.fill_to_key[next_token]
                        else:
                            params['fill'] = next_token
                        i += 2
                        continue
                    
                    # Check for border
                    elif token in ['border', 'edge']:
                        if next_token in self.border_to_key:
                            params['border'] = self.border_to_key[next_token]
                        else:
                            params['border'] = next_token
                        i += 2
                        continue
                    
                    # Check for direction
                    elif token in ['direction', 'dir', 'pointing', 'facing']:
                        if next_token in self.direction_to_key:
                            params['direction'] = self.direction_to_key[next_token]
                        else:
                            params['direction'] = next_token
                        i += 2
                        continue
                
                # Check for standalone parameters
                if token in ['solid', 'filled', 'empty', 'hollow']:
                    params['fill'] = token
                    i += 1
                    continue
                
                if in_color_list:
                    self._add_color(params, self._color_key(token))
                    i += 1
                    continue

                if token in self.color_to_key:
                    params['color'] = self.color_to_key[token]
                    i += 1
                    continue
                
                if token in self.font_to_key:
                    params['font'] = self.font_to_key[token]
                    i += 1
                    continue
                
                if token in self.fill_to_key:
                    params['fill'] = self.fill_to_key[token]
                    i += 1
                    continue
                
                # "light blue" is a color, not a light border, unless the
                # border is named after it ("with light blue border").
                light_color = token == 'light' and i + 1 < len(remaining) \
                    and self._color_key(remaining[i + 1]) is not None \
                    and remaining[i + 2:i + 3] not in (['border'], ['edge'])
                # On a shape these words describe the drawing ("a tree with a
                # star"): they are a frame only if a border is mentioned.
                bare_word = shape not in ('banner', 'box') \
                    and self.border_to_key.get(token) in ('wavy', 'light', 'star', 'plus') \
                    and not {'border', 'edge'} & set(remaining)
                if token in self.border_to_key and not light_color and not bare_word:
                    params['border'] = self.border_to_key[token]
                    i += 1
                    continue

                i += 1

        # "color blurple": drop it, and let the executor say so. Checked only
        # here because in "color light blue" a real color follows the word.
        unknown_color = None
        if 'color' in params and not all(self._color_key(c) for c in params['color'].split(',')):
            unknown_color = params.pop('color')
            if unknown_color in self.PARAM_KEYWORDS or unknown_color in ('with', 'and', 'in', 'of', 'using'):
                unknown_color = None    # "color with border double": no color was named
        
        # Map shape to command name
        shape_to_command = {
            'rectangle': 'rectangle',
            'square': 'rectangle',
            'triangle': 'triangle',
            'pyramid': 'triangle',
            'circle': 'circle',
            'ball': 'circle',
            'wheel': 'circle',
            'heart': 'heart',
            'diamond': 'diamond',
            'rhombus': 'diamond',
            'spiral': 'spiral',
            'snail': 'spiral',
            'volute': 'spiral',
            'tree': 'tree',
            'christmas_tree': 'tree',
            'star': 'star',
            'hexagon': 'hexagon',
            'hex': 'hexagon',
            'oval': 'oval',
            'ellipse': 'oval',
            'arrow': 'arrow',
            'pentagon': 'pentagon',
            'butterfly': 'butterfly',
            'flower': 'flower',
            'gradient': 'gradient',
            'degrade': 'gradient',
            'checkerboard': 'checkerboard',
            'chessboard': 'checkerboard',
            'random': 'random_art',
            'emoji': 'random_emoji',
            'emoticon': 'random_emoji',
            'animal': 'random_animal',
            'creature': 'random_animal',
            'text': 'text_to_ascii',
            'banner': 'banner',
            'box': 'box',
            # Smart commands
            'smart': 'smart',
            'surprise': 'surprise',
            'surprise me': 'surprise',
            'random art': 'random',
            'interesting': 'interesting',
            'amazing': 'amazing',
            'minimal': 'minimal',
            'simple': 'minimal',
            'clean': 'minimal',
            'complex': 'complex',
            'detailed': 'complex',
            'elaborate': 'complex',
            'geometric': 'geometric',
            'geometry': 'geometric',
            'nature': 'nature',
            'abstract': 'abstract',
            'pattern': 'abstract',
            'design': 'abstract',
        }
        
        command_name = shape_to_command.get(shape, shape) if shape else None

        # "art"/"painting" share the 'abstract' shape key with "abstract",
        # "pattern" and "design" (smart-mode patterns), but they ask for
        # free-form random art, which takes a size and a color.
        if shape == 'abstract' and shape_word in ('art', 'painting'):
            command_name = 'random_art'

        # "dog"/"cat"/etc. are synonyms for the generic 'animal' shape key,
        # but unlike "animal"/"creature" they name one specific animal —
        # route those to specific_animal so e.g. "dog" always draws a dog
        # instead of a random pick among all animals.
        if shape == 'animal' and shape_word not in (None, 'animal', 'creature'):
            command_name = 'specific_animal'

        # "box" is the text box ("a box with text HI"), but "a box 10x5"
        # whose only content is dimensions asks for a rectangle - otherwise
        # the dimensions get captured as the box's text ("10X5"). A box
        # whose text merely contains a number ("a box HELLO 2025") stays one.
        if command_name == 'box' and shape_idx >= 0:
            content = []
            for tok in tokens[shape_idx + 1:]:
                if tok in ('color', 'colour', 'font', 'style', 'fill', 'filled',
                           'pattern', 'border', 'edge', 'char', 'character'):
                    break
                if tok not in ('a', 'an', 'the', 'with', 'of', 'size'):
                    content.append(tok)
            if content and all(re.fullmatch(r'\d+(x\d+)?|x|by', t) for t in content):
                command_name = 'rectangle'
                # It is a shape after all, so the bare-word rule above applies
                if params.get('border') in ('wavy', 'light', 'star', 'plus') \
                        and not {'border', 'edge'} & set(tokens):
                    del params['border']

        # Build params with numbers
        final_params = params.copy()
        if unknown_color:
            final_params['unknown_color'] = unknown_color
        if command_name == 'specific_animal' and 'animal' not in final_params:
            final_params['animal'] = shape_word
        # "a big cat" / "a large dog" -> the bigger drawing (ANIMALS_BIG)
        if command_name in ('specific_animal', 'random_animal') and \
                any(t in self.BIG_WORDS for t in tokens):
            final_params['big'] = True
        if numbers:
            if command_name in ['rectangle', 'random_art']:
                if len(numbers) >= 2:
                    final_params['width'] = numbers[0]
                    final_params['height'] = numbers[1]
                elif len(numbers) == 1:
                    final_params['width'] = numbers[0]
                    final_params['height'] = numbers[0]
            elif command_name == 'circle':
                if numbers:
                    final_params['radius'] = numbers[0]
            elif command_name in ['triangle', 'tree']:
                # execute_parsed_command reads these two as 'height'
                final_params['height'] = numbers[0]
            elif command_name in ['diamond', 'spiral', 'star', 'hexagon', 'pentagon',
                                  'butterfly', 'flower', 'arrow']:
                final_params['size'] = numbers[0]
            elif command_name == 'oval':
                if len(numbers) >= 2:
                    final_params['width'] = numbers[0]
                    final_params['height'] = numbers[1]
                else:
                    # default oval is 5:1, so keep that ratio for a single number
                    final_params['width'] = numbers[0]
                    final_params['height'] = max(1, numbers[0] // 5)
            elif command_name == 'heart':
                if numbers:
                    final_params['size'] = min(max(numbers[0], 1), 8)
            elif command_name in ['checkerboard', 'gradient']:
                if numbers:
                    final_params['size'] = numbers[0]

        # A color named before the shape counts ("a red heart"), unless one was
        # given after it. Not for text, where the words are the text itself,
        # and not black: "a black cat" describes the cat, and black ink is
        # invisible on a dark terminal ("color black" still works).
        if 'color' not in final_params and shape not in (None, 'text'):
            for token in tokens[:max(shape_idx, 0)]:
                if token in self.color_to_key and self.color_to_key[token] != 'black':
                    self._add_color(final_params, self.color_to_key[token])

        # A fill named before the shape counts too ("a dotted red heart"), unless
        # one was given after it. Only the adjectives right before the shape: the
        # "stars" in "draw stars on a heart" are not one.
        if 'fill' not in final_params and command_name in self.FILLABLE_COMMANDS:
            for n in range(shape_idx - 1, -1, -1):
                token = tokens[n]
                if token in self.NOT_ADJECTIVES or token in self.ACTION_VERBS:
                    break
                if token in self.fill_to_key and token not in self.NOT_A_FILL_BEFORE_SHAPE \
                        and tokens[max(n - 1, 0)] not in ('border', 'edge'):
                    final_params['fill'] = self.fill_to_key[token]
                    break

        # Apply the mood's default color, unless the user already gave one
        if mood_key:
            final_params.setdefault('mood', mood_key)
            if 'color' not in final_params:
                effect = self.MOOD_EFFECTS.get(mood_key, {})
                if 'color' in effect:
                    final_params['color'] = effect['color']

        # Add char if not specified
        if 'char' not in final_params:
            final_params['char'] = '#'
        
        # Handle text commands: capture everything up to the next recognized
        # keyword (e.g. "write HELLO with font small" -> text="HELLO",
        # rather than swallowing "with font small" into the text itself).
        if command_name == 'text_to_ascii' and 'text' not in final_params:
            # For write/type/print/convert, shape_idx was already advanced
            # past the verb (and any article) to the first content token.
            # For "draw a text HELLO"-style commands, shape found via the
            # generic shape_to_key scan, shape_idx still points AT the
            # "text"/"word"/... keyword itself, so content starts one past it.
            if action in self.TEXT_VERBS:
                text_start = shape_idx if shape_idx >= 0 else len(tokens)
            else:
                text_start = shape_idx + 1 if shape_idx >= 0 else len(tokens)
            if text_start < len(tokens):
                # Only treat a leading 'a'/'an'/'the' as an article to skip
                # when something follows it - otherwise a genuine one-word
                # payload that collides with an article ("write A") would
                # be swallowed and nothing would be left to capture.
                if self._is_article(tokens, text_start):
                    text_start += 1
                text_end = text_start
                while text_end < len(tokens) and tokens[text_end] not in self.TEXT_STOP_WORDS:
                    text_end += 1
                if text_end == text_start:
                    text_end = len(tokens)
                final_params['text'] = ' '.join(tokens[text_start:text_end]).upper()

        # Handle banner/box commands: same idea, skipping the shape word
        # itself and the optional "with text" marker before capturing.
        if command_name in ('banner', 'box') and 'text' not in final_params:
            text_start = shape_idx + 1
            while text_start < len(tokens) and tokens[text_start] in ('with', 'text', 'a', 'an', 'the'):
                # As above: don't swallow a one-word payload that collides
                # with an article ("with text A") when it's all that's left.
                if tokens[text_start] in ('a', 'an', 'the') and not self._is_article(tokens, text_start):
                    break
                text_start += 1
            text_end = text_start
            while text_end < len(tokens) and tokens[text_end] not in self.FRAMED_TEXT_STOP_WORDS:
                # "hello with dotted border": the border word ends the text too
                if self._is_postfix_border(tokens, text_end):
                    break
                text_end += 1
            # The text ended on a keyword, so the "with" that led up to it
            # ("hello with dotted border", "hello with a dotted border") is
            # not part of it. Only "with" and an article right after it go:
            # "plan a color red" keeps its "A". At the end of the command
            # nothing is dropped.
            if text_end < len(tokens):
                if text_end - text_start > 2 and tokens[text_end - 1] in ('a', 'an', 'the') \
                        and tokens[text_end - 2] == 'with':
                    text_end -= 1
                if text_end - text_start > 1 and tokens[text_end - 1] == 'with':
                    text_end -= 1
            if text_end > text_start:
                final_params['text'] = ' '.join(tokens[text_start:text_end]).upper()

        # Build result dict
        result = {
            'raw': command,
            'command': command_name,
            'params': final_params,
        }
        
        return result if command_name else None
    
    def extract_numbers(self, text: str) -> list:
        """Extract all numbers from text."""
        import re
        # Patterns: 10, 10x5, 10 x 5, 10-5, 10:5, 10,5
        patterns = [
            r'(\d+)\s*x\s*(\d+)',  # 10x5 or 10 x 5
            r'(\d+)[-:](\d+)',       # 10-5 or 10:5
            r'(\d+),(\d+)',         # 10,5
        ]
        numbers = []
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                numbers.extend([int(n) for n in match])
        
        # Isolated numbers
        isolated = re.findall(r'\b(\d+)\b', text)
        for num in isolated:
            if int(num) not in numbers:
                numbers.append(int(num))
        
        return numbers
    
    def extract_char(self, text: str) -> Optional[str]:
        """Extract a drawing character from text."""
        import re
        # Patterns: "with #", "using *", "char @"
        patterns = [
            r'[wW]ith\s+["\']?([#*O@+=\-_\.\s])["\']?',
            r'[uU]sing\s+["\']?([#*O@+=\-_\.\s])["\']?',
            r'[cC]har\s+["\']?([#*O@+=\-_\.\s])["\']?',
            r'character\s+["\']?([#*O@+=\-_\.\s])["\']?',
            r'symbol\s+["\']?([#*O@+=\-_\.\s])["\']?',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                char = match.group(1)
                if char and char != ' ':
                    return char
        return None


class ASCIIArtCLI:
    """Main CLI class for ASCII Art Generator."""
    
    def __init__(self):
        self.menu = Menu("ASCII Art Generator")
        self.setup_menu()
        self.parser = ENCommandParser()
        self.intelligent_mode = False
    
    def setup_menu(self) -> None:
        """Setup all menu items."""
        self.menu.add_item('t', 'Text to ASCII', self.menu_text_to_ascii,
                          'Convert text to ASCII art', 'Text & Fonts')
        self.menu.add_item('r', 'Rectangle', self.menu_rectangle,
                          'Draw a rectangle', 'Shapes')
        self.menu.add_item('tr', 'Triangle', self.menu_triangle,
                           'Draw a triangle', 'Shapes')
        self.menu.add_item('c', 'Circle', self.menu_circle,
                           'Draw a circle', 'Shapes')
        self.menu.add_item('h', 'Heart', self.menu_heart,
                           'Draw a heart', 'Shapes')
        self.menu.add_item('d', 'Diamond', self.menu_diamond,
                           'Draw a diamond', 'Shapes')
        self.menu.add_item('tree', 'Tree', self.menu_tree,
                           'Draw a Christmas tree', 'Shapes')
        self.menu.add_item('g', 'Gradient', self.menu_gradient,
                           'Generate a gradient', 'Patterns')
        self.menu.add_item('cb', 'Checkerboard', self.menu_checkerboard,
                           'Generate a checkerboard', 'Patterns')
        self.menu.add_item('s', 'Spiral', self.menu_spiral,
                           'Generate a spiral', 'Patterns')
        self.menu.add_item('ra', 'Random Art', self.menu_random_art,
                           'Generate random art', 'Random')
        self.menu.add_item('a', 'Random Animal', self.menu_random_animal,
                           'Generate a random animal', 'Random')
        self.menu.add_item('e', 'Random Emoji', self.menu_random_emoji,
                           'Generate a random emoji', 'Random')
        self.menu.add_item('b', 'Banner', self.menu_banner,
                           'Create a banner', 'Text & Fonts')
        self.menu.add_item('box', 'Text Box', self.menu_box,
                           'Create a text box', 'Text & Fonts')
        self.menu.add_item('img', 'Image to ASCII', self.menu_image_to_ascii,
                           'Convert an image file to ASCII art', 'Text & Fonts')
        self.menu.add_item('spin', 'Spinner', lambda: spinner_animation(2.0),
                           'Show a spinner', 'Animations')
        self.menu.add_item('pb', 'Progress Bar', lambda: progress_bar(3.0),
                           'Show progress bar', 'Animations')
        self.menu.add_item('show', 'Showcase', self.menu_showcase,
                           'Display showcase', 'Main')
        self.menu.add_item('i', 'Intelligent Mode', self._activate_intelligent_mode,
                           'Speak in natural English!', 'Main')
        self.menu.add_item('?', 'Help', self.menu_help,
                           'Show help', 'Main')
    
    def menu_text_to_ascii(self) -> None:
        """Text to ASCII menu."""
        print(f"\n{Colors.OKBLUE}=== Text to ASCII ==={Colors.ENDC}")
        print(f"Available fonts: {', '.join(get_available_fonts())} "
              "(any FIGlet font name, e.g. slant, also works if pyfiglet is installed)")
        text = input("Enter text: ").strip() or "ASCII"
        font = input("Font (small) [small]: ").strip() or 'small'
        print(f"\n{Colors.OKGREEN}{text_to_ascii(text, font)}{Colors.ENDC}")
    
    def menu_rectangle(self) -> None:
        """Rectangle menu."""
        print(f"\n{Colors.OKBLUE}=== Rectangle ==={Colors.ENDC}")
        try:
            width = int(input("Width: ") or "40")
            height = int(input("Height: ") or "8")
            char = input("Character [#]: ") or "#"
            filled = input("Filled? (y/n) [y]: ").lower() or "y"
            print(f"\n{Colors.OKGREEN}{draw_rectangle(width, height, char, filled == 'y')}{Colors.ENDC}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_triangle(self) -> None:
        """Triangle menu."""
        print(f"\n{Colors.OKBLUE}=== Triangle ==={Colors.ENDC}")
        print("Directions: up, down, left, right")
        try:
            height = int(input("Height: ") or "8")
            char = input("Character [*]: ") or "*"
            direction = input("Direction [up]: ").strip() or "up"
            print(f"\n{Colors.OKGREEN}{draw_triangle(height, char, direction)}{Colors.ENDC}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_circle(self) -> None:
        """Circle menu."""
        print(f"\n{Colors.OKBLUE}=== Circle ==={Colors.ENDC}")
        try:
            radius = int(input("Radius: ") or "8")
            char = input("Character [O]: ") or "O"
            print(f"\n{Colors.OKGREEN}{draw_circle(radius, char)}{Colors.ENDC}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_heart(self) -> None:
        """Heart menu."""
        print(f"\n{Colors.OKBLUE}=== Heart ==={Colors.ENDC}")
        try:
            size = int(input("Size (1-12) [6]: ") or "6")
            char = input("Character [*]: ") or "*"
            print(f"\n{Colors.OKGREEN}{draw_heart(size, char)}{Colors.ENDC}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_diamond(self) -> None:
        """Diamond menu."""
        print(f"\n{Colors.OKBLUE}=== Diamond ==={Colors.ENDC}")
        try:
            size = int(input("Size: ") or "8")
            char = input("Character [*]: ") or "*"
            print(f"\n{Colors.OKGREEN}{draw_diamond(size, char)}{Colors.ENDC}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_tree(self) -> None:
        """Tree menu."""
        print(f"\n{Colors.OKBLUE}=== Christmas Tree ==={Colors.ENDC}")
        try:
            height = int(input("Height: ") or "8")
            char = input("Character [*]: ") or "*"
            print(f"\n{Colors.OKGREEN}{generate_tree(height, char)}{Colors.ENDC}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_gradient(self) -> None:
        """Gradient menu."""
        print(f"\n{Colors.OKBLUE}=== Gradient ==={Colors.ENDC}")
        try:
            width = int(input("Width: ") or "32")
            height = int(input("Height: ") or "8")
            print(f"\n{Colors.OKGREEN}{generate_gradient(width, height)}{Colors.ENDC}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_checkerboard(self) -> None:
        """Checkerboard menu."""
        print(f"\n{Colors.OKBLUE}=== Checkerboard ==={Colors.ENDC}")
        try:
            size = int(input("Size: ") or "12")
            chars = input("Characters [# ]: ") or "# "
            print(f"\n{Colors.OKGREEN}{generate_checkerboard(size, chars)}{Colors.ENDC}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_spiral(self) -> None:
        """Spiral menu."""
        print(f"\n{Colors.OKBLUE}=== Spiral ==={Colors.ENDC}")
        try:
            size = int(input("Size [18]: ") or "18")
            char = input("Character [*]: ") or "*"
            print(f"\n{Colors.OKGREEN}{generate_spiral(size, char)}{Colors.ENDC}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_random_art(self) -> None:
        """Random art menu."""
        print(f"\n{Colors.OKBLUE}=== Random Art ==={Colors.ENDC}")
        try:
            width = int(input("Width [30]: ") or "30")
            height = int(input("Height [16]: ") or "16")
            art = self._random_art(width, height)
            if '\033[' not in art:
                art = f"{Colors.OKGREEN}{art}{Colors.ENDC}"
            print(f"\n{art}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_random_animal(self) -> None:
        """Random animal menu."""
        print(f"\n{Colors.OKBLUE}=== Random Animal ==={Colors.ENDC}")
        print(f"\n{chr(10).join(smart_gen.generate_animal_art())}")

    def menu_random_emoji(self) -> None:
        """Random emoji menu."""
        print(f"\n{Colors.OKBLUE}=== Random Emoji ==={Colors.ENDC}")
        print(f"\n{self._random_emoji()}")
    
    def menu_banner(self) -> None:
        """Banner menu."""
        print(f"\n{Colors.OKBLUE}=== Banner ==={Colors.ENDC}")
        text = input("Text: ").strip() or "HELLO"
        try:
            width = int(input("Width [50]: ") or "50")
            char = input("Border char [=]: ") or "="
            print(f"\n{Colors.OKGREEN}{create_banner(text, width, char)}{Colors.ENDC}")
        except ValueError:
            print(f"{Colors.FAIL}Invalid input.{Colors.ENDC}")
    
    def menu_box(self) -> None:
        """Box menu."""
        print(f"\n{Colors.OKBLUE}=== Text Box ==={Colors.ENDC}")
        text = input("Text: ").strip() or "Hello\nWorld"
        char = input("Border char [#]: ") or "#"
        print(f"\n{Colors.OKGREEN}{create_box(text, None, char)}{Colors.ENDC}")

    def menu_image_to_ascii(self) -> None:
        """Image to ASCII menu."""
        print(f"\n{Colors.OKBLUE}=== Image to ASCII ==={Colors.ENDC}")
        path = input("Image path: ").strip()
        if not path:
            print(f"{Colors.FAIL}No path given.{Colors.ENDC}")
            return
        try:
            width = int(input("Width [100]: ") or "100")
        except ValueError:
            width = 100
        color = (input("Color? (y/n) [n]: ").strip().lower() or "n") == "y"
        self._render_image({'path': path, 'width': width, 'color': color})

    def _activate_intelligent_mode(self) -> None:
        """Activate intelligent mode."""
        self.intelligent_mode = True
        print(f"{Colors.OKGREEN}Activating intelligent mode...{Colors.ENDC}")
        time.sleep(0.5)
        self.run_intelligent_mode()
    
    def _print_specific_animal(self, animal_name: str, color: Optional[str] = None,
                               big: bool = False) -> None:
        """Print ASCII art for a specific animal by name.

        Falls back to a plausible substitute (see get_animal_art) with an
        explanatory note when there's no bespoke drawing for animal_name,
        instead of failing outright.
        """
        art, has_dedicated_art = get_animal_art(animal_name, big)
        if not has_dedicated_art:
            print(f"{Colors.WARNING}No dedicated drawing for '{animal_name}' yet - here is a similar one:{Colors.ENDC}")
        print(f"\n{self._apply_color(art, color)}")

    def _render_image(self, params: Dict[str, Any]) -> None:
        """Convert an image file to ASCII art and print it (see image_art.py)."""
        if params.get('error'):
            print(f"{Colors.FAIL}{params['error']}{Colors.ENDC}")
            return
        path = params.get('path', '')
        width = params.get('width', 100)
        color = params.get('color', False)
        extra = {k: params[k] for k in ('ramp', 'invert', 'contrast', 'gamma',
                                        'auto_contrast', 'dither', 'edges', 'braille', 'crop') if k in params}
        try:
            art = image_to_ascii(path, width=width, color=color, **extra)
        except ImportError as exc:
            print(f"{Colors.FAIL}{exc}{Colors.ENDC}")
        except FileNotFoundError:
            print(f"{Colors.FAIL}Image not found: {path}{Colors.ENDC}")
        except ValueError as exc:
            print(f"{Colors.FAIL}{exc}{Colors.ENDC}")
        except Exception as exc:
            print(f"{Colors.FAIL}Could not read image '{path}': {exc}{Colors.ENDC}")
        else:
            print(f"\n{art}\n")

    def menu_showcase(self) -> None:
        """Display showcase."""
        print(f"\n{Colors.HEADER}=== ASCII Art Showcase ==={Colors.ENDC}\n")
        print(f"{Colors.OKBLUE}Text to ASCII:{Colors.ENDC}")
        print(text_to_ascii("HELLO"))
        print()
        print(f"{Colors.OKBLUE}Shapes:{Colors.ENDC}")
        print(draw_heart(2, '*'))
        print(draw_diamond(3, '*'))
        print()
        print(f"{Colors.OKBLUE}Tree:{Colors.ENDC}")
        print(generate_tree(4))
        print()
        print(f"{Colors.OKBLUE}Random:{Colors.ENDC}")
        print(f"Animal: {random_animal()}")
        print(f"Emoji: {random_emoji(big=False)}")
        print()
        print(f"{Colors.OKBLUE}Banner:{Colors.ENDC}")
        print(create_banner("ASCII ART", 40))
        print()
    
    def menu_help(self) -> None:
        """Display help."""
        print(f"\n{Colors.HEADER}=== Help ==={Colors.ENDC}")
        print("""
ASCII Art Generator - Generate ASCII art from text, shapes and patterns

Features:
- Convert text to ASCII art with different fonts
- Draw geometric shapes (rectangle, triangle, circle, heart, diamond, star, hexagon, oval, arrow, pentagon, butterfly, flower)
- Generate patterns (gradient, checkerboard, spiral, crosshatch, honeycomb, wave, zigzag)
- Create random art, animals and emojis
- Generate banners and text boxes
- Display animations (spinner, progress bar)

Usage:
- Type a menu option to select it
- Type 'q' to quit
- Follow the instructions for each function

INTELLIGENT MODE (type 'i' to activate):
- draw a heart -> generates a heart
- make a rectangle 10x5 with # -> draws rectangle 10x5 with #
- create a circle with radius 8 -> creates circle with radius 8
- write "HELLO" in ASCII -> converts HELLO to ASCII art
- show examples -> displays the showcase
- surprise me -> generates interesting random art
- help -> shows this help
        """)
    
    @staticmethod
    def _is_frame_style(border_style: Optional[str]) -> bool:
        """True for a border only `apply_border` draws, not one of BORDER_CHARS.

        Banners and boxes frame themselves from BORDER_CHARS; every other style
        the generator knows (fancy, rounded, dotted, ...) goes through
        `apply_border`, the same code the shapes use. 'none' and unknown names
        keep the default frame.
        """
        return (bool(border_style) and border_style != 'none'
                and border_style not in BORDER_CHARS
                and border_style in get_available_border_styles())

    def _create_custom_banner(self, text: str, width: int = 50, char: str = '=',
                                color: Optional[str] = None, border_style: Optional[str] = None) -> str:
        """Create a custom banner with color and border style support."""
        if self._is_frame_style(border_style):
            # A style only apply_border draws (fancy, rounded, ...): frame the
            # three content rows with it and keep the banner's total width.
            inner = max(width - border_overhead(border_style, char), len(text) + 2)
            rows = [' ' * inner, text.center(inner), ' ' * inner]
            return self._apply_color('\n'.join(apply_border(rows, border_style, char)), color)

        # Get border characters based on style
        if border_style:
            top_char, bottom_char, left_char, right_char = get_border_chars(border_style)
        else:
            top_char = bottom_char = left_char = right_char = char
        
        padding = (width - len(text) - 2) // 2
        border = top_char * width
        lines = [
            border,
            left_char + ' ' * (width - 2) + right_char,
            left_char + ' ' * padding + text + ' ' * (width - padding - len(text) - 2) + right_char,
            left_char + ' ' * (width - 2) + right_char,
            bottom_char * width
        ]
        result = '\n'.join(lines)
        
        # Apply color
        result = self._apply_color(result, color)
        
        return result

    def _create_custom_box(self, text: str, border_char: str = '#', 
                           color: Optional[str] = None, border_style: Optional[str] = None) -> str:
        """Create a custom box with color and border style support."""
        if self._is_frame_style(border_style):
            lines = text.split('\n')
            inner = max(len(line) for line in lines)
            rows = [' ' + line.ljust(inner) + ' ' for line in lines]
            return self._apply_color('\n'.join(apply_border(rows, border_style, border_char)), color)

        # Get border characters based on style
        if border_style:
            top_char, bottom_char, left_char, right_char = get_border_chars(border_style)
        else:
            top_char = bottom_char = left_char = right_char = border_char
        
        lines = text.split('\n')
        width = max(len(line) for line in lines) + 4
        
        border = top_char * width
        result = [border]
        for line in lines:
            padding = width - len(line) - 3
            result.append(left_char + ' ' + line + ' ' * padding + right_char)
        result.append(bottom_char * width)
        
        output = '\n'.join(result)
        
        # Apply color
        output = self._apply_color(output, color)
        
        return output

    def _random_art(self, width: int, height: int, color: Optional[str] = None) -> str:
        """Random art from the smart generator; an explicit color replaces its own."""
        return self._override_color(
            '\n'.join(smart_gen.generate_interesting_art('random', width, height)), color)

    def _random_emoji(self, color: Optional[str] = None, mood: Optional[str] = None) -> str:
        """A composed face (matching the mood, if given), in the given color
        or one that suits it."""
        lines, mood = emoji_face(mood if mood in MOOD_FACES else None)
        return self._apply_color('\n'.join(lines), color or emoji_color(mood))

    def _override_color(self, art: str, color: Optional[str] = None) -> str:
        """An explicit color replaces whatever the smart generator picked."""
        if color:
            return self._apply_color(re.sub(r'\033\[[0-9;]*m', '', art), color)
        return art

    def _apply_color(self, content: str, color: Optional[str] = None) -> str:
        """Apply color to content if specified."""
        if color:
            names = color.lower().split(',')
            # 'rainbow', or a list such as 'red,blue': one color per line, cycling.
            cycle = RAINBOW_COLORS if any(n in ('rainbow', 'multicolor', 'multicolour') for n in names) \
                else names if len(names) > 1 else None
            if cycle:
                lines = content.split('\n')
                return '\n'.join(
                    self._apply_color(line, cycle[i % len(cycle)])
                    for i, line in enumerate(lines)
                )
            # Use smart generator's color mapping which includes light colors
            color_map = {
                'black': '\033[30m',
                'red': '\033[31m',
                'green': '\033[32m',
                'yellow': '\033[33m',
                'blue': '\033[34m',
                'magenta': '\033[35m',
                'cyan': '\033[36m',
                'white': '\033[37m',
                'bright_black': '\033[90m',
                'bright_red': '\033[91m',
                'bright_green': '\033[92m',
                'bright_yellow': '\033[93m',
                'bright_blue': '\033[94m',
                'bright_magenta': '\033[95m',
                'bright_cyan': '\033[96m',
                'bright_white': '\033[97m',
                'light_black': '\033[90m',
                'light_red': '\033[91m',
                'light_green': '\033[92m',
                'light_yellow': '\033[93m',
                'light_blue': '\033[94m',
                'light_magenta': '\033[95m',
                'light_cyan': '\033[96m',
                'light_white': '\033[97m',
                'reset': '\033[0m',
            }
            color_code = color_map.get(color.lower(), '\033[0m')
            return color_code + content + '\033[0m'
        return content
    
    def execute_parsed_command(self, command_dict: Dict[str, Any]) -> bool:
        """Execute a parsed command dictionary. False when the command is not one it knows."""
        command = command_dict.get('command', '')
        params = command_dict.get('params', {})
        
        # Handle compound commands
        if command == 'compound':
            parts = command_dict.get('parts', [])
            print(f"\n{Colors.OKBLUE}=== Compound Command ==={Colors.ENDC}")
            for i, part in enumerate(parts, 1):
                print(f"\n{Colors.OKBLUE}[{i}/{len(parts)}]{Colors.ENDC}")
                self.execute_parsed_command(part)
            return True

        if params.get('unknown_color'):
            print(f"{Colors.WARNING}Unknown color '{params['unknown_color']}'. "
                  f"Available colors: {', '.join(self.parser.COLOR_SYNONYMS)}{Colors.ENDC}")
        
        # Handle smart generation commands
        if command in ['smart', 'surprise', 'random', 'interesting', 'amazing', 'minimal', 'complex', 'geometric', 'nature', 'abstract']:
            art = smart_gen.generate_from_command(command)
            joined = '\n'.join(art)
            # smart_gen already colors its own output line-by-line when it
            # picks a color; wrapping that in another color here nests ANSI
            # codes and the inner reset kills the outer color early. Only
            # apply the default green wrap when the art has no color of its
            # own.
            if '\033[' in joined:
                print(f"\n{joined}")
            else:
                print(f"\n{Colors.OKGREEN}{joined}{Colors.ENDC}")
            return True
        
        # Extract style parameters for smart patterns
        fill_pattern = params.get('fill', params.get('pattern', 'solid'))
        border = params.get('border', 'none')
        char = params.get('char', '#')
        color = params.get('color')
        font = params.get('font', 'small')
        border_style = params.get('border_style', border)
        
        # Add new shapes to command mapping
        def render_shape(shape_name, *args):
            shape_func = {
                'rectangle': draw_rectangle,
                'triangle': draw_triangle,
                'circle': draw_circle,
                'heart': draw_heart,
                'diamond': draw_diamond,
                'tree': generate_tree,
                'spiral': generate_spiral,
                'star': draw_star,
                'hexagon': draw_hexagon,
                'oval': draw_oval,
                'arrow': draw_arrow,
                'pentagon': draw_pentagon,
                'butterfly': draw_butterfly,
                'flower': draw_flower,
            }.get(shape_name)
            if shape_func:
                art = shape_func(*args)
                rendered = self._apply_style_to_art(art, params)
                print(f"\n{'\n'.join(rendered)}")
        
        command_mapping = {
            'text_to_ascii': lambda: print(f"\n{self._apply_color(text_to_ascii(params.get('text', 'ASCII'), font), color)}"),
            'rectangle': lambda: render_shape('rectangle', params.get('width', 40), params.get('height', 8), char, params.get('filled', True)),
            'triangle': lambda: render_shape('triangle', params.get('height', 8), char, params.get('direction', 'up')),
            'circle': lambda: render_shape('circle', params.get('radius', 8), char),
            'heart': lambda: render_shape('heart', params.get('size', 6), char),
            'diamond': lambda: render_shape('diamond', params.get('size', 8), char),
            'tree': lambda: render_shape('tree', params.get('height', 8), char),
            'star': lambda: render_shape('star', params.get('size', 7), char),
            'hexagon': lambda: render_shape('hexagon', params.get('size', 8), char),
            'oval': lambda: render_shape('oval', params.get('width', 40), params.get('height', 8), char),
            'arrow': lambda: render_shape('arrow', params.get('direction', 'right'), params.get('size', 8), char),
            'pentagon': lambda: render_shape('pentagon', params.get('size', 8), char),
            'butterfly': lambda: render_shape('butterfly', params.get('size', 8), char),
            'flower': lambda: render_shape('flower', params.get('size', 7), char),
            'gradient': lambda: print(f"\n{self._apply_color(generate_gradient(params.get('width', 32), params.get('height', 8)), color)}"),
            'checkerboard': lambda: print(f"\n{self._apply_color(generate_checkerboard(params.get('size', 12), params.get('chars', '# ')), color)}"),
            'spiral': lambda: render_shape('spiral', params.get('size', 18), char),
            'random_art': lambda: print(f"\n{self._random_art(params.get('width', 30), params.get('height', 16), color)}"),
            'random_animal': lambda: print(f"\n{self._override_color(chr(10).join(smart_gen.generate_animal_art(big=params.get('big', True))), color)}"),
            'random_emoji': lambda: print(f"\n{self._random_emoji(color, params.get('mood'))}"),
            'banner': lambda: print(f"\n{self._create_custom_banner(params.get('text', 'ASCII'), params.get('width', 50), params.get('char', '='), color, border_style)}"),
            'box': lambda: print(f"\n{self._create_custom_box(params.get('text', 'Hello\nWorld'), params.get('char', '#'), color, border_style)}"),
            'spinner': lambda: spinner_animation(params.get('duration', 2.0)),
            'progress_bar': lambda: progress_bar(params.get('duration', 3.0)),
            'showcase': self.menu_showcase,
            'help': self.menu_help,
            'quit': lambda: None,
            'specific_animal': lambda: self._print_specific_animal(params.get('animal', 'crow'), color, params.get('big', False)),
            'image_to_ascii': lambda: self._render_image(params),
        }
        
        if command in command_mapping:
            command_mapping[command]()
            return True
        print(f"{Colors.FAIL}Command not recognized: {command}{Colors.ENDC}")
        return False
    
    def _apply_style_to_art(self, art: List[str], params: Dict[str, Any]) -> List[str]:
        """Apply fill pattern, border, and color to art based on params."""
        if not art:
            return art
        
        fill_pattern = params.get('fill', params.get('pattern', 'solid'))
        border = params.get('border', 'none')
        char = params.get('char', '#')
        color = params.get('color')
        
        # Convert to list if it's a single string
        if isinstance(art, str):
            art = art.split('\n')
        
        # Apply fill pattern, masked to the shape's own silhouette (a naive
        # whole-grid swap would replace e.g. a hexagon with a plain rectangle)
        if fill_pattern in ('braille', 'shaded') and isinstance(art, list) and art:
            # Redrawn in Braille dots, in the same lines and columns: smoother
            # edges, and with 'shaded' a lit-from-the-top-left inside.
            art = braille_art(art, shaded=fill_pattern == 'shaded')
        elif fill_pattern != 'solid' and isinstance(art, list) and art:
            art = mask_fill_pattern(art, fill_pattern, char)

        # Apply border if specified
        if border != 'none' and isinstance(art, list) and art:
            art = apply_border(art, border, char)
        
        # Apply color. Colorize the whole block in one call (rather than
        # each line separately) so 'rainbow' can cycle a color per line -
        # calling _apply_color per line would give every line the same
        # single-element cycle position instead of a gradient down the shape.
        if color and isinstance(art, list) and art:
            art = self._apply_color('\n'.join(art), color).split('\n')

        return art
    
    def _show_intro(self) -> None:
        """Show the startup banner once per session (run() and intelligent mode both ask)."""
        if getattr(self, '_intro_shown', False):
            return
        self._intro_shown = True
        show_intro()

    def run_intelligent_mode(self) -> None:
        """Run the CLI in intelligent mode (natural language)."""
        if sys.stdin is None:    # stdin closed (`<&-`): input() would raise RuntimeError
            print(f"{Colors.WARNING}No input available (stdin is closed).{Colors.ENDC}")
            return
        self._show_intro()
        
        print(f"\n{Colors.OKBLUE}=== INTELLIGENT MODE ==={Colors.ENDC}")
        print(f"{Colors.OKBLUE}Type in natural English (e.g., 'draw a heart' or 'make a rectangle 10x5'){Colors.ENDC}")
        print(f"{Colors.OKBLUE}Type 'teach <word> as <mood>' to teach a new mood synonym (e.g. 'teach ecstatic as happy').{Colors.ENDC}")
        print(f"{Colors.OKBLUE}Type 'menu' to return to menu or 'q' to quit.{Colors.ENDC}\n")
        
        while True:
            try:
                user_input = input(f"{Colors.BOLD}What would you like? {Colors.ENDC}").strip()
                
                if not user_input:
                    continue
                
                # Check for mode switch commands
                if user_input.lower() in ['menu', 'm']:
                    print(f"{Colors.OKGREEN}Returning to menu...{Colors.ENDC}")
                    self.intelligent_mode = False
                    break
                
                if user_input.lower() in ['q', 'quit', 'exit']:
                    print(f"\n{Colors.OKGREEN}Goodbye!{Colors.ENDC}")
                    sys.exit(0)

                if user_input.lower().startswith('teach '):
                    self._handle_teach_command(user_input)
                    continue

                # Parse the command
                parsed = self.parser.parse_command(user_input)
                
                if parsed:
                    command = parsed.get('command')
                    if command == 'quit':
                        print(f"\n{Colors.OKGREEN}Goodbye!{Colors.ENDC}")
                        sys.exit(0)
                    self.execute_parsed_command(parsed)
                    print()  # Add spacing
                else:
                    # Try to give helpful suggestions
                    print(f"{Colors.WARNING}Could not understand. Try this:{Colors.ENDC}")
                    self._suggest_commands(user_input)
                    
            except KeyboardInterrupt:
                print(f"\n{Colors.WARNING}Use 'q' to quit or 'menu' to return to menu.{Colors.ENDC}")
            except EOFError:
                print(f"\n{Colors.OKGREEN}Goodbye!{Colors.ENDC}")
                sys.exit(0)
            except Exception as e:
                print(f"{Colors.FAIL}Error: {e}{Colors.ENDC}")
    
    def _handle_teach_command(self, user_input: str) -> None:
        """Handle 'teach <word> as <mood>' - registers a new mood synonym."""
        body = user_input[len('teach '):].strip()
        known_moods = ', '.join(sorted(self.parser.MOOD_SYNONYMS))

        if ' as ' not in body:
            print(f"{Colors.WARNING}Usage: teach <word> as <mood>{Colors.ENDC}")
            print(f"  Known moods: {known_moods}")
            return

        word, _, mood = body.partition(' as ')
        word = word.strip()
        mood = mood.strip()

        if self.parser.teach_mood(word, mood):
            print(f"{Colors.OKGREEN}Learned: '{word}' now means mood '{mood}'.{Colors.ENDC}")
        else:
            print(f"{Colors.FAIL}Unknown mood '{mood}'. Known moods: {known_moods}{Colors.ENDC}")

    def _suggest_commands(self, user_input: str) -> None:
        """Suggest possible commands based on user input."""
        suggestions = []
        text_lower = user_input.lower()
        
        # Check for known shapes
        for shape_key, synonyms in self.parser.SHAPE_SYNONYMS.items():
            for syn in synonyms:
                if syn.lower() in text_lower:
                    suggestions.append(f"- Try: 'draw a {syn}'")
                    break
        
        # Check for actions
        if any(v in text_lower for v in ['help', '?']):
            suggestions.append("- Type 'help' to see the help")
        
        if any(v in text_lower for v in ['quit', 'exit']):
            suggestions.append("- Type 'q' or 'quit' to exit")
        
        if any(v in text_lower for v in ['menu']):
            suggestions.append("- Type 'menu' to return to main menu")
        
        if not suggestions:
            suggestions = [
                "- Example: 'draw a heart'",
                "- Example: 'make a rectangle 10x5'",
                "- Example: 'write HELLO in ASCII'",
                "- Example: 'show examples'",
                "- Type 'help' to see all options"
            ]
        
        for suggestion in suggestions[:3]:  # Show max 3 suggestions
            print(f"  {suggestion}")
    
    def run(self) -> None:
        """Run the CLI."""
        # Check if we should start in intelligent mode
        if self.intelligent_mode:
            self.run_intelligent_mode()
        else:
            self.menu.run()


def main(intelligent: bool = False):
    """Main entry point; `intelligent=True` skips the menu and starts in intelligent mode."""
    setup_console()
    enable_utf8_output()
    cli = ASCIIArtCLI()
    cli.intelligent_mode = intelligent
    cli.run()


if __name__ == "__main__":
    main()
