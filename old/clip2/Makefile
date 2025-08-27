.PHONY: fmt serve evals batch setup webhook help

# Default target
help:
	@echo "Available targets:"
	@echo "  setup   - Configure environment variables"
	@echo "  fmt     - Format code with ruff and black"
	@echo "  serve   - Start webhook server with uvicorn"
	@echo "  evals   - Run evaluations"
	@echo "  batch   - Submit batch evaluations"
	@echo "  webhook - Test webhook functionality"
	@echo "  help    - Show this help message"

# Setup environment variables
setup:
	python setup_env.py

# Format code
fmt:
	ruff check --fix src/
	black src/

# Start webhook server
serve:
	uvicorn src.webhook_server:app --reload --port $(shell python -c "from src.config import get_port; print(get_port())")

# Run evaluations
evals:
	python src/run_evals.py

# Submit batch evaluations
batch:
	python src/submit_batch.py

# Test webhook functionality
webhook:
	python src/webhook_tools.py list

# Install dependencies
install:
	pip install -e .

# Install development dependencies
install-dev:
	pip install -e ".[dev]"

# Run tests
test:
	pytest tests/ -v

# Run linting
lint:
	ruff check src/
	black --check src/

# Run type checking
typecheck:
	mypy src/

# Clean up generated files
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete 