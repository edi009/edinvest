PYTHON = .venv/bin/python
PIP    = .venv/bin/pip

.PHONY: install lint fmt test run dist

install:
	$(PIP) install -r requirements-dev.txt
	$(PIP) install -e .

lint:
	.venv/bin/flake8 src/ tests/

fmt:
	.venv/bin/black src/ tests/

test:
	$(PYTHON) -m pytest

run:
	$(PYTHON) -m edinvest

dist:
	.venv/bin/pyinstaller edinvest.spec --distpath dist --workpath build/pyinstaller
