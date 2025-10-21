.PHONY: help install dev run docker-build docker-up docker-down clean test lint format

help:  ## Show this help message
	@echo "Bot AI Assistant - Make Commands"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install:  ## Install dependencies
	pip install -r requirements.txt

dev:  ## Install in development mode with dev dependencies
	pip install -e ".[dev]"

run:  ## Run Bot AI Assistant
	python main.py

run-new:  ## Run Bot using new modular structure
	python -m src.bot.main

docker-build:  ## Build Docker image
	docker build -t bot-ai-assistant .

docker-up:  ## Start Docker containers
	docker-compose up -d

docker-down:  ## Stop Docker containers
	docker-compose down

docker-logs:  ## View Docker logs
	docker-compose logs -f

docker-restart:  ## Restart Docker containers
	docker-compose restart

clean:  ## Clean up generated files
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/

test:  ## Run tests
	pytest tests/ -v

test-cov:  ## Run tests with coverage
	pytest tests/ --cov=src --cov-report=html --cov-report=term

lint:  ## Run linters
	flake8 src/ --max-line-length=100
	mypy src/

format:  ## Format code with black
	black src/ tests/ --line-length=100

setup:  ## First time setup
	@echo "Setting up Bot AI Assistant..."
	mkdir -p data config_backups config_profiles screenshots
	cp config/config.env.example config/.env
	@echo "Done! Edit config/.env and run 'make install'"

structure:  ## Show project structure
	@echo "Bot AI Assistant Project Structure:"
	@tree -I '__pycache__|*.pyc|*.egg-info|venv|env' -L 3

info:  ## Show project information
	@echo "Bot AI Assistant v2.0"
	@echo "Python: $(shell python --version)"
	@echo "Pip: $(shell pip --version)"
	@echo "Docker: $(shell docker --version 2>/dev/null || echo 'Not installed')"

