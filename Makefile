PYTHON ?= $(shell command -v python3.11 || command -v /opt/homebrew/opt/python@3.11/bin/python3.11 || command -v python3)
VENV_DIR := .venv
VENV_PY := $(VENV_DIR)/bin/python
VENV_PIP := $(VENV_DIR)/bin/pip
export PYTHONPATH := src

.PHONY: help venv install run test benchmark clean docker-run

help:
	@echo "VoiceGuard - Problem 4: AI Voice Agent Safety & Invariant Verification"
	@echo "Targets:"
	@echo "  make run        - Verify Python, setup venv/deps if needed, run sample audit pipeline"
	@echo "  make test       - Run unit, integration, adversarial, and concurrency tests with coverage"
	@echo "  make benchmark  - Run performance & throughput benchmarks"
	@echo "  make docker-run - Build and run VoiceGuard in Docker"
	@echo "  make clean      - Remove caches, reports, and virtual environment"

venv:
	@if [ ! -d "$(VENV_DIR)" ]; then \
		$(PYTHON) -m venv $(VENV_DIR); \
	fi
	@$(VENV_PY) -c "import sys; assert sys.version_info >= (3, 11), f'Python 3.11+ required, got {sys.version}'"

install: venv
	@$(VENV_PIP) install --quiet --disable-pip-version-check -r requirements.txt

run: install
	@PYTHONPATH=src $(VENV_PY) -m voiceguard.main --generate-sample --report report.json

test: install
	@PYTHONPATH=src $(VENV_PY) -m pytest tests/unit tests/integration tests/adversarial --cov=voiceguard --cov-report=term-missing -q

benchmark: install
	@PYTHONPATH=src $(VENV_PY) -m pytest tests/performance -v -s

docker-run:
	docker build -t voiceguard:latest .
	docker run --rm voiceguard:latest

clean:
	rm -rf $(VENV_DIR) .pytest_cache .coverage htmlcov report.json benchmark_report.json
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
