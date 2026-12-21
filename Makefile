PYTHON ?= python3
UV ?= uv
PLUGIN_DIR := red-hat-guided-troubleshooting

.PHONY: validate validate-plugin validate-skills

validate: validate-plugin validate-skills

validate-plugin:
	$(PYTHON) scripts/validate_plugin.py

validate-skills:
	$(UV) run --no-project --with-requirements requirements-lint.txt skilllint check --platform codex --filter-type skills --no-color --output-format concise $(PLUGIN_DIR)
