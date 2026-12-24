.PHONY: test run check install

test:
	python3 -B -m unittest discover -s tests -v

run:
	./lever/scripts/lever --help

check: test
	ruff check lever/scripts/lever lever/scripts/dashboard.py install.py tests
	ruff format --check lever/scripts/lever lever/scripts/dashboard.py install.py tests
	mypy --check-untyped-defs lever/scripts/lever lever/scripts/dashboard.py install.py tests

install:
	./install.sh $(HOSTS)
