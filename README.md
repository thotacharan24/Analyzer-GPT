# Analyzer GPT

AI-powered CSV data analysis backend.

## Description

Analyzer GPT is a FastAPI backend for uploading CSV files and generating data insights automatically. It supports CSV upload, data quality metadata, chart generation, exploratory analysis, and custom Python code execution against uploaded datasets.

## Features

- Upload CSV
- Data analysis
- Churn insights
- API endpoints
- Mock insight generation and strategy recommendations

## Tech stack

- FastAPI
- Python
- Pandas
- NumPy
- Matplotlib
- OpenAI SDK (optional for agent-based insights)

## Run instructions

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Start the API server:

```bash
uvicorn backend.main:app --reload --port 8002
```

## API endpoints

- `GET /` — Basic health and status check
- `GET /health` — Service readiness and data load status
- `POST /upload` — Upload a CSV file and load it into memory
- `POST /analyze` — Ask a question about the uploaded data and receive insights, critique, strategy, and a chart image
- `POST /analyze-data` — Run structured numeric analysis with summary statistics and chart output
- `POST /execute-code` — Execute custom Python code against the loaded dataset

## Example use cases

- Upload customer churn data and inspect key numeric trends
- Ask business questions like "Which metric should we optimize next?"
- Simulate what-if scenarios with percentage changes
- Execute custom Python scripts against the current dataset

## Future improvements

- Add authentication and API keys
- Add OpenAI-based analysis endpoints with prompt tuning
- Add dataset versioning and history
- Add frontend dashboard for interactive analytics
- Add secure sandboxing for code execution
