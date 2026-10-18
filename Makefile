SHELL := /bin/sh

PYTHON ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
NPM ?= npm

.PHONY: test build run-backend

# Offline verification only: no package installation, API calls, or model
# downloads. Dependencies must already have been installed during setup.
test:
	$(PYTHON) -m unittest discover -s tests -p 'test_local.py'
	$(NPM) run build

build:
	$(NPM) run build

run-backend:
	$(PYTHON) -m gunicorn backend.web.forensic_web_app:app --bind 0.0.0.0:5001 --timeout 120
