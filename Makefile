.PHONY: setup data test lint app refresh
setup:
	pip install -r requirements-dev.txt
data:
	PYTHONPATH=src python -m cycling.pipeline
refresh:
	PYTHONPATH=src python -m cycling.ingest && PYTHONPATH=src python -m cycling.pipeline
test:
	pytest
lint:
	ruff check . && ruff format --check .
app:
	streamlit run app/Overview.py
