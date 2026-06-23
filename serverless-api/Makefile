# =============================================================================
# Serverless Task API — Makefile
# =============================================================================

ENV        ?= dev
AWS_REGION ?= us-east-1
PROJECT    := serverless-api

ANSIBLE_DIR  := ansible
TERRAFORM_DIR := terraform
SRC_DIR      := src/tasks
DIST_DIR     := dist

.PHONY: help bootstrap build deploy test destroy lint validate clean

# ---------------------------------------------------------------------------
# Help
# ---------------------------------------------------------------------------
help: ## Show available targets
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

# ---------------------------------------------------------------------------
# Bootstrap — create remote Terraform state backend (S3 + DynamoDB)
# ---------------------------------------------------------------------------
bootstrap: ## Bootstrap remote state backend (ENV=dev|prod)
	ansible-playbook \
		$(ANSIBLE_DIR)/playbooks/bootstrap.yml \
		-i $(ANSIBLE_DIR)/inventory/localhost.yml \
		-e "env=$(ENV)" \
		-e "aws_region=$(AWS_REGION)"

# ---------------------------------------------------------------------------
# Build — package Lambda dependencies into a deployment zip
# ---------------------------------------------------------------------------
build: ## Build Lambda deployment package
	ansible-playbook \
		$(ANSIBLE_DIR)/playbooks/build.yml \
		-i $(ANSIBLE_DIR)/inventory/localhost.yml \
		-e "dist_dir=$(DIST_DIR)"

# ---------------------------------------------------------------------------
# Deploy — apply Terraform and publish Lambda
# ---------------------------------------------------------------------------
deploy: build ## Deploy infrastructure (ENV=dev|prod)
	ansible-playbook \
		$(ANSIBLE_DIR)/playbooks/deploy.yml \
		-i $(ANSIBLE_DIR)/inventory/localhost.yml \
		-e "env=$(ENV)" \
		-e "aws_region=$(AWS_REGION)" \
		-e "dist_dir=$(DIST_DIR)"

# ---------------------------------------------------------------------------
# Test — post-deploy smoke tests
# ---------------------------------------------------------------------------
test: ## Run post-deploy smoke tests (ENV=dev|prod)
	ansible-playbook \
		$(ANSIBLE_DIR)/playbooks/test.yml \
		-i $(ANSIBLE_DIR)/inventory/localhost.yml \
		-e "env=$(ENV)" \
		-e "aws_region=$(AWS_REGION)"

# ---------------------------------------------------------------------------
# Destroy — tear down infrastructure (use with caution)
# ---------------------------------------------------------------------------
destroy: ## Destroy infrastructure (ENV=dev|prod)
	cd $(TERRAFORM_DIR) && \
		terraform init -backend-config="key=$(ENV)/$(PROJECT)/terraform.tfstate" && \
		terraform destroy \
			-var-file="environments/$(ENV).tfvars" \
			-var="aws_region=$(AWS_REGION)" \
			-auto-approve

# ---------------------------------------------------------------------------
# Lint & Validate
# ---------------------------------------------------------------------------
lint: ## Lint Terraform, Ansible, and Python
	terraform -chdir=$(TERRAFORM_DIR) fmt -check -recursive
	terraform -chdir=$(TERRAFORM_DIR) validate
	ansible-lint $(ANSIBLE_DIR)/playbooks/*.yml 2>/dev/null || true
	python3 -m py_compile $(SRC_DIR)/handler.py

validate: ## Validate Terraform configuration
	cd $(TERRAFORM_DIR) && terraform validate

# ---------------------------------------------------------------------------
# Clean
# ---------------------------------------------------------------------------
clean: ## Remove build artifacts
	rm -rf $(DIST_DIR) $(SRC_DIR)/vendor $(SRC_DIR)/__pycache__
	find . -name '*.pyc' -delete
	find . -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true
