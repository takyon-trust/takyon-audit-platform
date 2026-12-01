SHELL := /usr/bin/env bash
.SHELLFLAGS := -euo pipefail -c

AWS_REGION ?= ap-southeast-1
CFN_DIR := infra/cfn
GUARD_DIR := infra/guard
CFN_GUARD ?= cfn-guard
UV ?= uv
UVX ?= uvx
CHECKOV_VERSION ?= 3.4.11
EMULATOR_PORT ?= 9297
EMULATOR_DIR := $(HOME)/.aws/emulator/$(EMULATOR_PORT)
EMULATOR_ENV := $(HOME)/.aws/emulator/$(EMULATOR_PORT).env
EMULATOR_IMAGE := takyon-aws-emulator:local
EMULATOR_CONTAINER := takyon-aws-emulator-$(EMULATOR_PORT)

.PHONY: help install-dev install-ci-core install-ci-iac install-ci-integration emulator-start emulator-health emulator-stop lint test test-unit test-integration test-smoke test-e2e cfn-lint cfn-guard checkov evals verify

help: ## Show available local & CI/CD targets
	@grep -E '^[a-zA-Z0-9_-]+:.*?## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-22s %s\n", $$1, $$2}'

install-dev: ## Sync all dev & CI Python tools from uv.lock (SHA-256 verified)
	$(UV) sync --group dev --locked

install-ci-core: ## Sync locked core Python CI tools (ruff, pytest) from uv.lock
	$(UV) sync --only-group ci-core --locked

install-ci-iac: ## Sync locked IaC Python tools (cfn-lint) from uv.lock
	$(UV) sync --only-group ci-iac --locked

install-ci-integration: ## Sync locked core + integration tools (pytest, boto3, moto) from uv.lock
	$(UV) sync --no-default-groups --group ci-core --group ci-integration --locked

emulator-start: ## Start local AWS Emulator on 127.0.0.1:9297 (native Linux binary or hardened Docker)
	@mkdir -p "$(EMULATOR_DIR)"
	@if [ -x /opt/aws-emulator/bin/aws-emulator ] || command -v aws-emulator >/dev/null 2>&1; then \
		BIN="$$(command -v aws-emulator || echo /opt/aws-emulator/bin/aws-emulator)"; \
		echo "Starting native AWS Emulator ($$BIN) on 127.0.0.1:$(EMULATOR_PORT)..."; \
		nohup "$$BIN" -p "$(EMULATOR_PORT)" -t off --idle-timeout 900 >"$(EMULATOR_DIR)/emulator.log" 2>&1 & \
		echo $$! >"$(EMULATOR_DIR)/emulator.pid"; \
	else \
		echo "Building and starting hardened AWS Emulator Docker container on 127.0.0.1:$(EMULATOR_PORT)..."; \
		docker build -q -t "$(EMULATOR_IMAGE)" tests/integration/aws-emulator >/dev/null; \
		docker rm -f "$(EMULATOR_CONTAINER)" >/dev/null 2>&1 || true; \
		docker run -d --rm --name "$(EMULATOR_CONTAINER)" \
			--cap-drop ALL --security-opt no-new-privileges --read-only \
			-p "127.0.0.1:$(EMULATOR_PORT):9297" \
			-e EMULATOR_TELEMETRY=off \
			-v "$(EMULATOR_DIR):/home/emulator/.aws/emulator/9297" \
			"$(EMULATOR_IMAGE)" -p 9297 -t off --idle-timeout 900 >/dev/null; \
	fi
	@for i in $$(seq 1 30); do \
		if [ -f "$(EMULATOR_DIR)/ca.pem" ] && [ "$$(curl -fsS --cacert "$(EMULATOR_DIR)/ca.pem" "https://127.0.0.1:$(EMULATOR_PORT)/__admin/health" 2>/dev/null || true)" = "ok" ]; then \
			break; \
		fi; \
		sleep 1; \
	done
	@if [ ! -f "$(EMULATOR_DIR)/ca.pem" ] || [ "$$(curl -fsS --cacert "$(EMULATOR_DIR)/ca.pem" "https://127.0.0.1:$(EMULATOR_PORT)/__admin/health" 2>/dev/null || true)" != "ok" ]; then \
		echo "AWS Emulator failed to become healthy on 127.0.0.1:$(EMULATOR_PORT)" >&2; \
		[ -f "$(EMULATOR_DIR)/emulator.log" ] && cat "$(EMULATOR_DIR)/emulator.log" >&2 || true; \
		exit 1; \
	fi
	@{ \
		echo 'unset AWS_ACCESS_KEY_ID AWS_SECRET_ACCESS_KEY AWS_SESSION_TOKEN AWS_PROFILE AWS_DEFAULT_PROFILE AWS_WEB_IDENTITY_TOKEN_FILE AWS_ROLE_ARN AWS_CONTAINER_CREDENTIALS_RELATIVE_URI AWS_CONTAINER_CREDENTIALS_FULL_URI'; \
		echo 'export AWS_ENDPOINT_URL="https://127.0.0.1:$(EMULATOR_PORT)"'; \
		echo 'export AWS_CONFIG_FILE="$(EMULATOR_DIR)/config"'; \
		echo 'export AWS_SHARED_CREDENTIALS_FILE="$(EMULATOR_DIR)/emulator_credentials"'; \
		echo 'export AWS_CA_BUNDLE="$(EMULATOR_DIR)/ca.pem"'; \
		echo 'export AWS_REGION="$(AWS_REGION)"'; \
		echo 'export AWS_DEFAULT_REGION="$(AWS_REGION)"'; \
		echo 'export AWS_EC2_METADATA_DISABLED="true"'; \
	} >"$(EMULATOR_ENV)"
	@echo "AWS Emulator ready on https://127.0.0.1:$(EMULATOR_PORT) (env: $(EMULATOR_ENV))."

emulator-health: ## Verify AWS Emulator TLS health and isolated 000000000000 STS identity
	@HEALTH="$$(curl -fsS --cacert "$(EMULATOR_DIR)/ca.pem" "https://127.0.0.1:$(EMULATOR_PORT)/__admin/health")"; \
	test "$$HEALTH" = "ok"
	@source "$(EMULATOR_ENV)" && $(UV) run --no-default-groups --group ci-core --group ci-integration --locked python -c 'import boto3; ident = boto3.client("sts").get_caller_identity(); assert ident["Account"] == "000000000000", ident; print("AWS Emulator healthy:", ident["Arn"])'

emulator-stop: ## Stop local AWS Emulator (native process or Docker container)
	@if [ -f "$(EMULATOR_DIR)/emulator.pid" ]; then \
		PID="$$(cat "$(EMULATOR_DIR)/emulator.pid")"; \
		kill "$$PID" >/dev/null 2>&1 || true; \
		rm -f "$(EMULATOR_DIR)/emulator.pid"; \
	fi
	@if command -v docker >/dev/null 2>&1; then \
		docker rm -f "$(EMULATOR_CONTAINER)" >/dev/null 2>&1 || true; \
	fi
	@rm -f "$(EMULATOR_ENV)"
	@echo "AWS Emulator stopped."

lint: ## Run Ruff Python lint & Bandit SAST checks
	$(UV) run --only-group ci-core --locked ruff check .

test-unit: ## Run Level 1 unit tests
	$(UV) run --only-group ci-core --locked pytest tests/unit -v

test-integration: ## Run Level 2 integration tests (uses AWS Emulator when running)
	@if [ -f "$(EMULATOR_ENV)" ] && [ -f "$(EMULATOR_DIR)/ca.pem" ]; then \
		source "$(EMULATOR_ENV)" && $(UV) run --no-default-groups --group ci-core --group ci-integration --locked pytest tests/integration -v; \
	else \
		$(UV) run --no-default-groups --group ci-core --group ci-integration --locked pytest tests/integration -v; \
	fi

test-smoke: ## Run Level 5 repository & live smoke tests
	$(UV) run --only-group ci-core --locked pytest tests/smoke -v

test-e2e: ## Run Level 4 end-to-end tests
	$(UV) run --only-group ci-core --locked pytest tests/e2e -v

test: ## Run PR test suite (unit + integration + smoke)
	@if [ -f "$(EMULATOR_ENV)" ] && [ -f "$(EMULATOR_DIR)/ca.pem" ]; then \
		source "$(EMULATOR_ENV)" && $(UV) run --no-default-groups --group ci-core --group ci-integration --locked pytest tests/unit tests/integration tests/smoke -v; \
	else \
		$(UV) run --no-default-groups --group ci-core --group ci-integration --locked pytest tests/unit tests/integration tests/smoke -v; \
	fi

cfn-lint: ## Lint CloudFormation templates under infra/cfn/ (ap-southeast-1)
	@CFN_FILES="$$(find $(CFN_DIR) -type f \( -name '*.yaml' -o -name '*.yml' -o -name '*.json' \) 2>/dev/null || true)"; \
	if [ -n "$$CFN_FILES" ]; then \
		$(UV) run --only-group ci-iac --locked cfn-lint --regions $(AWS_REGION) $$CFN_FILES; \
	else \
		echo "No CloudFormation templates under $(CFN_DIR) yet; cfn-lint verified ready ($$($(UV) run --only-group ci-iac --locked cfn-lint --version))."; \
	fi

checkov: ## Run Checkov IaC security scan on infra/cfn/ and Terraform files (isolated via uvx)
	@IAC_FILES="$$(find . -not -path './.git/*' \( -name '*.tf' -o \( -path './$(CFN_DIR)/*' \( -name '*.yaml' -o -name '*.yml' -o -name '*.json' \) \) \))"; \
	if [ -n "$$IAC_FILES" ]; then \
		$(UVX) --from checkov==$(CHECKOV_VERSION) checkov -d . --framework cloudformation terraform --output cli --output sarif --output-file-path console,checkov-results; \
	else \
		echo "No CloudFormation or Terraform templates present yet; Checkov verified ready ($$($(UVX) --from checkov==$(CHECKOV_VERSION) checkov --version))."; \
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
