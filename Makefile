.PHONY: setup lint format test app notebook clean

VENV=.venv
PYTHON=$(VENV)/Scripts/python.exe
PIP=$(VENV)/Scripts/pip.exe
STREAMLIT=$(VENV)/Scripts/streamlit.exe
JUPYTER=$(VENV)/Scripts/jupyter.exe

setup:
	python -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	$(PIP) install -e .

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

format:
	$(PYTHON) -m ruff check --fix .
	$(PYTHON) -m ruff format .

test:
	$(PYTHON) -m pytest

app:
	$(STREAMLIT) run app/streamlit_app.py

notebook:
	$(JUPYTER) lab

clean:
	rm -rf .pytest_cache .ruff_cache htmlcov .coverage
