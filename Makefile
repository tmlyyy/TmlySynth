VENV          = .venv
PYTHON        = $(VENV)/bin/python3
PIP           = $(VENV)/bin/pip
SRC_DIR       = src
MAIN_SCRIPT   = $(SRC_DIR)/main.py

all: run

setup: $(VENV)

$(VENV):
	@python3 -m venv $(VENV)
	@$(PIP) install --upgrade pip
	@$(PIP) install mido

run: $(VENV)
	@$(PYTHON) $(MAIN_SCRIPT)

clean:
	@rm -f $(SRC_DIR)/*.mid *.mid
	@find . -type d -name "__pycache__" -exec rm -rf {} +

.PHONY: all setup run clean