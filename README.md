
# Categorical Feature Engineering Workbench

An interactive Python application for categorical data analysis,
schema validation, vocabulary indexing and feature encoding.

## Live Demo

[Open the application](ADD_YOUR_STREAMLIT_URL_HERE)

## Overview

The Categorical Feature Engineering Workbench transforms
categorical retail data into machine-learning-ready numerical
features.

It demonstrates Python data structures and efficient data
processing techniques through a modular application.

## Features

- CSV upload and schema validation
- Set-based missing-column detection
- Generator-based record processing
- Category counting with defaultdict
- Dictionary-comprehension vocabulary indexers
- Deterministic categorical integer encoding
- Regional return analysis
- Encoded CSV export
- Category mapping JSON export
- Automated unit tests

## Technology Stack

- Python 3.11
- Streamlit
- Pandas
- Plotly
- Python csv module
- collections.defaultdict
- unittest

## Required Dataset Columns

| Column | Description |
|---|---|
| order_id | Unique order identifier |
| region | Customer/order region |
| product_category | Product category |
| return_status | Returned or Not Returned |

## Project Structure

```text
categorical-feature-engineering-workbench/
├── app.py
├── pipeline.py
├── exceptions.py
├── sample_data.py
├── tests/
│   └── test_pipeline.py
├── screenshots/
│   └── dashboard.png
├── requirements.txt
├── README.md
└── .gitignore
