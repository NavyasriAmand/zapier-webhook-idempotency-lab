.PHONY: verify test lint hygiene numbers experiments evidence pages clean

verify: hygiene lint test numbers

hygiene:
	python3 tools/check_repo_hygiene.py

lint:
	python3 tools/check_lint.py

test:
	PYTHONPATH=src python3 tools/run_tests.py

numbers:
	python3 tools/check_numbers.py

experiments:
	PYTHONPATH=src python3 experiments/run_all.py

evidence:
	PYTHONPATH=src python3 tools/generate_evidence.py

pages:
	PYTHONPATH=src python3 tools/build_pages.py

clean:
	rm -rf coverage.json junit.xml reports/ __pycache__ .pytest_cache .ruff_cache
