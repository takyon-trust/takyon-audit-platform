SHELL := /usr/bin/env bash
.SHELLFLAGS := -euo pipefail -c

AWS_REGION ?= ap-southeast-1
CFN_DIR := infra/cfn
GUARD_DIR := infra/guard
CFN_GUARD ?= cfn-guard

.PHONY: help install-ci-core install-ci-iac lint test test-unit test-integration test-smoke test-e2e cfn-lint cfn-guard checkov evals verify

help: ## Show available local & CI/CD targets
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-18s %s\n", $$1, $$2}'

install-ci-core: ## Install SHA-256 hash-locked core Python CI tools (ruff, pytest)
	python3 -m pip install --require-hashes --only-binary=:all: -r .github/requirements-ci-core.txt

install-ci-iac: ## Install SHA-256 hash-locked IaC linters (cfn-lint, checkov + transitive deps)
	python3 -m pip install --require-hashes --only-binary=:all: -r .github/requirements-ci-iac.txt

lint: ## Run Ruff Python lint & Bandit SAST checks
	ruff check .

test-unit: ## Run Level 1 unit tests
	pytest tests/unit -v

test-integration: ## Run Level 2 integration tests
	pytest tests/integration -v

test-smoke: ## Run Level 5 repository & live smoke tests
	pytest tests/smoke -v

test-e2e: ## Run Level 4 end-to-end tests
	pytest tests/e2e -v

test: ## Run PR test suite (unit + integration + smoke)
	pytest tests/unit tests/integration tests/smoke -v

cfn-lint: ## Lint CloudFormation templates under infra/cfn/ (ap-southeast-1)
	@CFN_FILES="$$(find $(CFN_DIR) -type f \( -name '*.yaml' -o -name '*.yml' -o -name '*.json' \) 2>/dev/null || true)"; \
	if [ -n "$$CFN_FILES" ]; then \
		cfn-lint --regions $(AWS_REGION) $$CFN_FILES; \
	else \
		echo "No CloudFormation templates under $(CFN_DIR) yet; cfn-lint verified ready ($$(cfn-lint --version))."; \
	fi

checkov: ## Run Checkov IaC security scan on infra/cfn/ and Terraform files
	@IAC_FILES="$$(find . -not -path './.git/*' \( -name '*.tf' -o \( -path './$(CFN_DIR)/*' \( -name '*.yaml' -o -name '*.yml' -o -name '*.json' \) \) \))"; \
	if [ -n "$$IAC_FILES" ]; then \
		checkov -d . --framework cloudformation terraform --output cli --output sarif --output-file-path console,checkov-results; \
	else \
		echo "No CloudFormation or Terraform templates present yet; Checkov verified ready ($$(checkov --version))."; \
	fi

cfn-guard: ## Run AWS cfn-guard policy-as-code tests and validate infra/cfn/
	"$(CFN_GUARD)" --version
	"$(CFN_GUARD)" test \
		--rules-file $(GUARD_DIR)/takyon-security.guard \
		--test-data $(GUARD_DIR)/takyon-security_tests.yaml
	@CFN_FILES="$$(find $(CFN_DIR) -type f \( -name '*.yaml' -o -name '*.yml' -o -name '*.json' \) 2>/dev/null || true)"; \
	if [ -n "$$CFN_FILES" ]; then \
		"$(CFN_GUARD)" validate --rules $(GUARD_DIR)/takyon-security.guard --data $(CFN_DIR); \
	fi

evals: ## Run Promptfoo compliance guardrail evaluation suite
	PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1 npm --prefix tests/evals install --no-audit --no-fund --no-package-lock
	PROMPTFOO_DISABLE_TELEMETRY=1 PROMPTFOO_DISABLE_UPDATE=1 ./tests/evals/node_modules/.bin/promptfoo eval -c tests/evals/promptfooconfig.yaml --no-cache --no-write

verify: lint test cfn-lint checkov cfn-guard evals ## Run full local pre-PR verification suite
