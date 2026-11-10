BMAD_VERSION ?= 6.12.4
BMAD_MODULES ?= core,bmm
BMAD_TOOLS ?= windsurf

.PHONY: bmad-update help

bmad-update: ## Reinstall BMad (pinned version) with the project module tools/bmad-sng
	npx --yes bmad-method@$(BMAD_VERSION) install --directory . --action update \
		--modules $(BMAD_MODULES) --tools $(BMAD_TOOLS) \
		--custom-source ./tools/bmad-sng --no-shims --yes

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-15s %s\n", $$1, $$2}'
