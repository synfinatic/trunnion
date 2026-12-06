# SPDX-License-Identifier: GPL-3.0-or-later
TARGET         ?= pico2-w
BUILD          := build
BIN            := $(BUILD)/trunnion.uf2
SRCS           := $(shell find . -name '*.go' -not -path './$(BUILD)/*')
TINYGO_VERSION := $(shell cat .tinygo-version)
FUZZTIME       ?= 10s
# Firmware budgets in bytes. Flash leaves room for two OTA slots in 4 MB (F7).
FLASH_BUDGET   ?= 1500000
RAM_BUDGET     ?= 400000
# Markdown linter; keep the version in step with markdownlint-cli2-action in CI.
MDLINT         ?= npx --yes markdownlint-cli2@0.24.2

.PHONY: all build flash monitor size allocs tinygo-check \
        test fuzz vet lint mdlint fmt check hooks clean help

all: check build ## Default: all checks, then build firmware

## --- Host (no hardware) ---

test: ## Unit tests with the race detector
	go test -race ./internal/...

fuzz: ## Run each fuzz target for FUZZTIME (default 10s)
	FUZZTIME=$(FUZZTIME) ./scripts/fuzz.sh

vet: ## go vet host packages
	go vet ./internal/...

lint: mdlint ## golangci-lint host packages + markdownlint
	golangci-lint run ./internal/...

mdlint: ## Lint Markdown (100-char lines; see .markdownlint-cli2.yaml)
	$(MDLINT)

fmt: ## Format all Go code
	gofmt -s -w .

check: vet lint test ## vet + lint + test (what the pre-commit hook runs)

## --- Firmware (TinyGo) ---

tinygo-check: ## Verify installed TinyGo matches .tinygo-version
	@tinygo version | grep -q "tinygo version $(TINYGO_VERSION) " || \
	  { echo "need TinyGo $(TINYGO_VERSION), have: $$(tinygo version)"; exit 1; }

build: tinygo-check $(BIN) ## Build firmware UF2

$(BIN): $(SRCS) go.mod
	@mkdir -p $(BUILD)
	tinygo build -target=$(TARGET) -o $@ ./cmd/trunnion

size: tinygo-check ## Fail if firmware exceeds FLASH_BUDGET / RAM_BUDGET
	./scripts/size-check.sh $(TARGET) $(FLASH_BUDGET) $(RAM_BUDGET)

allocs: tinygo-check ## Report heap allocations in our packages
	tinygo build -target=$(TARGET) -o /dev/null \
	  -print-allocs='github.com/synfinatic/trunnion/.*' ./cmd/trunnion

flash: tinygo-check ## Build and flash a board held in BOOTSEL mode
	tinygo flash -target=$(TARGET) ./cmd/trunnion

monitor: ## Open the USB serial console
	tinygo monitor -target=$(TARGET)

## --- Repo ---

hooks: ## Install git pre-commit and commit-msg hooks
	git config core.hooksPath scripts/hooks
	@echo "hooks installed from scripts/hooks"

clean: ## Remove build output
	rm -rf $(BUILD)

help: ## Show this help
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "%-13s %s\n", $$1, $$2}'
