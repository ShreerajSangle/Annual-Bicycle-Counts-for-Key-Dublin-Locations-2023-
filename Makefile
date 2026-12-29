.PHONY: setup data forecast test lint app
setup:
	pip install -r requirements-dev.txt
data:
	python run.py
forecast:
	python -m src.forecast
test:
	pytest
lint:
	ruff check . && ruff format --check .
app:
	streamlit run app/Overview.py
