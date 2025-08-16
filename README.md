# Vehicle Registration Dashboard

Overview
--------
This repository contains an interactive dashboard and supporting code to analyse vehicle registration data derived from the Vahan portal. The project is oriented toward investment analysis and provides metrics for vehicle categories and manufacturers, including year-over-year (YoY) and quarter-over-quarter (QoQ) growth, market share, trends and summary investment recommendations.

Key features
------------
- Interactive web dashboard implemented with Streamlit
- Time-series and comparative visualisations using Plotly
- Data processing pipeline for monthly and quarterly aggregation
- YoY and QoQ growth calculations at category and manufacturer level
- Market share and concentration analysis
- Automated investment report generation

Technical architecture
----------------------
Backend components
- `src/data_scraper.py`: data collection and sample data generator
- `src/data_processor.py`: data cleaning, aggregation and metric computation
- `src/utils.py`: plotting and helper utilities

Frontend
- `src/dashboard.py`: Streamlit application that exposes filters, charts and insights

Data pipeline
-------------
Vahan Portal → Data Scraper → Raw CSV → Data Processor → Dashboard and Reports

Project structure
-----------------
```
├── src/
│   ├── dashboard.py
│   ├── data_processor.py
│   ├── data_scraper.py
│   └── utils.py
├── data/
│   ├── raw/
│   │   └── vahan_sample_data.csv
│   └── processed/
│       ├── monthly_analysis.csv
│       ├── quarterly_analysis.csv
│       └── investment_analysis_report.md
├── scripts/
│   ├── run_scraper.py
│   ├── generate_investment_report.py
│   └── demo.py
├── requirements.txt
└── README.md
```

Sample data
-----------
- Time period: January 2020 to August 2024 (sample generator)
- Vehicle categories: Two Wheeler, Three Wheeler, Four Wheeler
- Manufacturers: 19+ major manufacturers

Use cases
---------
For investors
- Market sizing and segmentation
- Identification of high-growth categories and manufacturers
- Competitive landscape and market concentration analysis

For analysts
- Historical trend analysis and benchmarking
- Data export for further modelling

For business leaders
- Strategic planning and product decisions based on registration trends

Development and local setup
---------------------------
Prerequisites
- Python 3.8 or later
- Virtual environment (recommended)

Steps
1. Create and activate a virtual environment
```bash
python -m venv .venv
source .venv/bin/activate  # macOS / Linux
```
2. Install dependencies
```bash
pip install -r requirements.txt
```
3. Generate sample data (one-time)
```bash
python scripts/run_scraper.py
```
4. (Optional) Generate investment report
```bash
python scripts/generate_investment_report.py
```
5. Launch the dashboard
```bash
streamlit run src/dashboard.py --server.port 8501
```
6. Open the dashboard in a browser: `http://localhost:8501`

Notes and caveats
-----------------
- The repository contains a sample data generator because direct scraping of the public Vahan dashboard may require controlled access, rate limiting and compliance with the portal's terms of use. The generator produces realistic sample data for development and demonstration.
- For production or research, consider requesting access to official APIs if available or implement a scraping strategy that respects rate limits and terms of service.

Deployment options
------------------
Local
- Run `streamlit run src/dashboard.py --server.port 8501` and expose port 8501.

Docker
- Example Dockerfile (create at project root):
```Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN python -m pip install --upgrade pip
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "src/dashboard.py", "--server.port", "8501", "--server.address", "0.0.0.0"]
```
- Build and run:
```bash
docker build -t vahan-dashboard .
docker run -p 8501:8501 vahan-dashboard
```

Streamlit Cloud (recommended for quick sharing)
- Push the repository to GitHub and connect it to Streamlit Cloud. Set the application entry point to `src/dashboard.py` and ensure `requirements.txt` is present.

Additional deployment targets
- Heroku, Render, AWS, GCP (use container or buildpack-based deployment).

Reporting and presentation
-------------------------
- The repository includes `scripts/generate_investment_report.py`, which writes an analysis markdown report to `data/processed/investment_analysis_report.md`.
- Use `RECORDING_GUIDE.md` for a concise 5-minute presentation script and checklist.

Contributing
------------
1. Fork the repository
2. Create a branch: `git checkout -b feature/your-feature`
3. Commit and push changes
4. Open a pull request for review

License
-------
This project is provided under the MIT License. See the `LICENSE` file for details.

Contact
-------
For questions or collaboration, update the repository issues or contact the maintainer via GitHub.
