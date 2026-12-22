PYTHON ?= python3
UV ?= uv
CLAUDE ?= claude
PLUGIN_DIR := red-hat-technical-advisor
CLAUDE_ARCHIVE := dist/claude/claude-red-hat-technical-advisor.zip
CODEX_MARKETPLACE := dist/codex/red-hat-technical-advisor
CODEX_ARCHIVE := dist/codex/codex-red-hat-technical-advisor.zip
STANDARD_ARCHIVE := dist/standard/red-hat-technical-advisor.zip

.PHONY: validate validate-plugin validate-skills claude-plugin codex-plugin standard-plugin build

validate: validate-plugin validate-skills

validate-plugin:
	$(PYTHON) scripts/validate_plugin.py

validate-skills:
	$(UV) run --no-project --with-requirements requirements-lint.txt skilllint check --platform codex --filter-type skills --no-color --output-format concise $(PLUGIN_DIR)

claude-plugin: validate
	$(PYTHON) scripts/prepare_claude_plugin.py --claude "$(CLAUDE)"

codex-plugin: validate
	$(PYTHON) scripts/prepare_codex_marketplace.py \
		--output "$(CODEX_MARKETPLACE)" \
		--archive "$(CODEX_ARCHIVE)"

standard-plugin: validate
	$(PYTHON) scripts/prepare_standard_plugin.py --archive "$(STANDARD_ARCHIVE)"

build: standard-plugin claude-plugin codex-plugin
