# ASCII Art Generator - Makefile
# Easier execution and development for the ASCII Art Generator project

# Interpreter used by every target. Linux/macOS generally only ship "python3";
# override on platforms where the binary has another name, e.g.:
#   make run PYTHON=python
PYTHON ?= python3

.PHONY: help run intelligent command test pytest install clean web

# Colors for output
GREEN = \033[0;32m
YELLOW = \033[1;33m
BLUE = \033[0;34m
NC = \033[0m

help: ## Show this help
	@echo "ASCII Art Generator - Available Commands:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(GREEN)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""

run: ## Start the project in menu mode
	@echo "$(BLUE)Starting ASCII Art Generator (menu mode)...$(NC)"
	$(PYTHON) run.py

intelligent: ## Start in intelligent mode
	@echo "$(BLUE)Starting ASCII Art Generator (intelligent mode)...$(NC)"
	$(PYTHON) run.py --intelligent

# Command shortcuts
command-draw: ## Draw a rectangle
	@$(PYTHON) run.py "draw a rectangle 10x5"

command-circle: ## Draw a circle
	@$(PYTHON) run.py "make a circle with radius 8"

command-heart: ## Draw a heart
	@$(PYTHON) run.py "draw a heart"

command-tree: ## Draw a tree
	@$(PYTHON) run.py "create a tree with height 10"

command-banner: ## Create a banner
	@$(PYTHON) run.py "make a banner with text ASCII ART"

command-text: ## Convert text to ASCII
	@$(PYTHON) run.py "write HELLO with font banner"

# Browser version
web: ## Build the browser version into _site/ and serve it on http://localhost:8000
	$(PYTHON) scripts/build_web.py --serve

# Test commands
test: ## Run basic tests
	@echo "$(BLUE)Running tests...$(NC)"
	@$(PYTHON) -c "from ascii_art_generator.ascii_art import draw_rectangle, draw_circle, draw_heart, draw_diamond, text_to_ascii; print('Import tests: OK')"
	@$(PYTHON) -c "from ascii_art_generator.cli import ENCommandParser; p = ENCommandParser(); print('Parser tests: OK')"
	@$(PYTHON) -c "from ascii_art_generator.cli import ENCommandParser; from ascii_art_generator.smart_generator import SmartGenerator; missing = set(ENCommandParser.BORDER_STYLE_SYNONYMS) - set(SmartGenerator.BORDER_STYLES); assert not missing, 'border styles the parser accepts but nothing draws: %s' % sorted(missing); print('Border styles: OK')"
	@$(PYTHON) -c "from ascii_art_generator.web_bridge import run_command as r; from ascii_art_generator.cli import ENCommandParser; p = ENCommandParser(); assert 'FIRST LIGHT' in r('box first light border fancy'), 'border word dropped from box text'; h = r('draw a heart size 2 border double'); assert r('draw a heart size 2 dotted border double') != h, 'fill dropped before border <style>'; assert r('make a banner hello with dotted border') == r('make a banner hello with border dotted'), 'postfix border not read'; assert 'FIRST LIGHT' in r('box first light border color red'), 'border word dropped before border color'; t = p.parse_command('banner hello with dotted border light blue'); assert 'HELLO' in str(t) and 'WITH' not in str(t), t; assert p.parse_command('write hello with shadow border')['params'].get('font') == 'shadow', 'shadow font dropped'; assert r('draw a heart size 2 light blue') == r('draw a heart size 2 color blue'), 'light blue read as a border'; assert p.parse_command('box hello with light blue border')['params'].get('border') == 'light', 'light border dropped before a color'; assert r('draw a tree 6 with a star') == r('draw a tree 6'), 'bare word drew a frame on a shape'; assert r('draw a box 10x5 color red wavy') == r('draw a rectangle 10x5 color red wavy'), 'bare word drew a frame on a box-rectangle'; print('Border parsing tests: OK')"
	@echo "$(GREEN)All tests passed!$(NC)"

pytest: ## Run the full test suite (needs: pip install -r requirements-dev.txt)
	$(PYTHON) -m pytest

test-shape: ## Test shape generation
	@echo "$(BLUE)Testing shapes...$(NC)"
	@$(PYTHON) run.py "draw a rectangle 5x3"
	@echo ""
	@$(PYTHON) run.py "make a circle with radius 5"

test-text: ## Test text conversion
	@echo "$(BLUE)Testing text...$(NC)"
	@$(PYTHON) run.py "write TEST with font small"

# Installation
install: ## Install dependencies
	@echo "$(BLUE)Installing dependencies...$(NC)"
	$(PYTHON) -m pip install -r requirements.txt 2>/dev/null || echo "$(YELLOW)No requirements.txt found$(NC)"
	@echo "$(GREEN)Installation complete!$(NC)"

# Clean
clean: ## Remove temporary files and cache
	@echo "$(BLUE)Cleaning temporary files...$(NC)"
	rm -rf __pycache__
	rm -rf */__pycache__
	rm -rf .pytest_cache
	rm -rf *.pyc
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true
	@echo "$(GREEN)Cleanup complete!$(NC)"

# Development commands
dev: run ## Start in development mode (alias for run)

# Show version
version: ## Show version
	@echo "$(BLUE)ASCII Art Generator v$$($(PYTHON) -c 'import ascii_art_generator as a; print(a.__version__)')$(NC)"
	@$(PYTHON) -c "import sys; print(f'Python: {sys.version}')"
