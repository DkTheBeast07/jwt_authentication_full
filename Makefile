# Makefile for JWT Authentication Django Project
#
# This Makefile provides convenient commands for common development tasks
# and project management. It simplifies complex command sequences into
# easy-to-remember make targets.
#
# Purpose:
# - Simplify common development tasks
# - Provide consistent command interface
# - Automate repetitive operations
# - Support both development and deployment workflows
# - Reduce human error in command execution
#
# Features:
# - Development server management
# - Database migration handling
# - Testing and coverage reporting
# - Docker container management
# - Project setup automation
# - Code quality tools
#
# Usage:
#   make help          - Show available commands
#   make setup         - Complete project setup
#   make run           - Start development server
#   make test          - Run test suite
#   make docker-run    - Run with Docker
#
# Requirements:
# - Python 3.11+ installed
# - pip package manager
# - Docker (for container commands)
# - Make utility (usually pre-installed on Unix systems)
#
# Windows Users:
# - Install make via chocolatey: choco install make
# - Or use individual commands directly

.PHONY: help install migrate test run clean docker-build docker-run

help:
	@echo "Available commands:"
	@echo "  install     - Install dependencies"
	@echo "  migrate     - Run database migrations"
	@echo "  test        - Run tests"
	@echo "  run         - Run development server"
	@echo "  clean       - Clean up files"
	@echo "  docker-build - Build Docker image"
	@echo "  docker-run  - Run with Docker Compose"

install:
	pip install -r requirements.txt

migrate:
	python manage.py makemigrations
	python manage.py migrate

test:
	python manage.py test
	coverage run --source='.' manage.py test
	coverage report

run:
	python manage.py runserver

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .coverage htmlcov/

docker-build:
	docker-compose build

docker-run:
	docker-compose up

setup:
	cp .env.example .env
	pip install -r requirements.txt
	python manage.py migrate
	python manage.py create_test_users
	python manage.py collectstatic --noinput