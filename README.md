# AutoInsight: Automated Data Analytics and Visualization Dashboard

A web dashboard where a user uploads spreadsheet data (CSV / Excel), chooses analysis options, and instantly gets
data-quality checks, statistical summaries, automatic insights, filters, interactive charts and downloadable reports.
No coding is needed from the user.

---

## 1. How to run (quick start)

### Option A: double-click (Windows)
Open the `Automated_Data_Analytics_Dashboard` folder and double-click **`run.bat`**.

### Option B: from a terminal

```bash
# 1. go into the project folder
cd D:\my_self\pg\Automated_Data_Analytics_Dashboard

# 2. install dependencies (first time only)
python -m pip install -r requirements.txt

# 3. start the dashboard
python -m streamlit run app.py
```

The dashboard opens in your browser at **http://localhost:8501**.
To stop it, press **Ctrl + C** in the terminal.

> **Notes**
> - Always use `python -m pip` and `python -m streamlit`. Plain `streamlit run app.py` gives
>   *"'streamlit' is not recognized"* when Python's Scripts folder is not on PATH.
> - The very first time, Streamlit may ask for an **Email**. It is optional: leave it blank and press **Enter**.
>   It never asks again.

### Optional: use a virtual environment

```bash
cd D:\my_self\pg\Automated_Data_Analytics_Dashboard
python -m venv venv
venv\Scripts\activate              # Windows
# source venv/bin/activate         # Linux / macOS
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### Run the tests

```bash
cd D:\my_self\pg\Automated_Data_Analytics_Dashboard
python -m pytest -q tests
```

### Regenerate the sample dataset (optional)

```bash
python sample_data\generate_sample.py
```

---

## 2. Dashboard pages

| Page | What it does |
|---|---|
| **Overview** | Executive KPIs, automatic plain-language insights and quick auto-generated charts |
| **Data Explorer** | Browse the filtered records, column schema (type, non-null, unique) and missing-value analysis |
| **Chart Builder** | Build interactive charts: Bar, Line, Area, Scatter (with trendline), Histogram, Box, Pie/Donut, Correlation heatmap; save them to the report |
| **Advanced Analysis** | Correlation (Pearson / Spearman / Kendall), group-by aggregation, time-series trend with moving average, IQR outlier detection |
| **Export & Report** | Download filtered data (CSV), data + summary tables (Excel), and a full interactive HTML report (printable to PDF) |
| **Data Source & Cleaning** | Upload CSV / XLSX / XLS (multi-sheet supported) or use the sample dataset; remove duplicates, trim text, handle missing values (drop / mean / median / mode), override detected column types |

**Filters** (category multi-select, numeric range sliders, date-range picker) update every page live.

---

## 3. Technology stack

| Tool | Purpose |
|---|---|
| Python 3.10+ | Programming language |
| Streamlit | Web user interface |
| Pandas, NumPy | Data processing and statistics |
| Plotly | Interactive charts |
| OpenPyXL, xlrd | Reading / writing Excel files |
| Statsmodels | Regression trendlines on scatter charts |
| Pytest | Unit testing |

---

## 4. Project structure

```
pg/
└── Automated_Data_Analytics_Dashboard/
    ├── app.py                    # Streamlit dashboard: pages, layout and workflow
    ├── run.bat                   # one-click launcher for Windows
    ├── requirements.txt          # Python dependencies
    ├── README.md                 # this file
    ├── .streamlit/
    │   └── config.toml           # dark theme and UI settings
    ├── src/                      # core logic (independent of the UI)
    │   ├── __init__.py
    │   ├── data_loader.py        # file reading, date parsing, column-type detection
    │   ├── cleaning.py           # duplicate / missing-value / text cleaning
    │   ├── analysis.py           # statistics, correlation, group-by, time series, outliers, insights
    │   ├── charts.py             # Plotly chart builders and styling
    │   └── report.py             # CSV / Excel / HTML report export
    ├── sample_data/
    │   ├── generate_sample.py    # script that creates the demo dataset
    │   └── sales_data.csv        # 1,512-row demo sales data (with deliberate quality issues)
    └── tests/
        └── test_core.py          # unit tests for loading, cleaning, analysis, charts and reports
```

---

## 5. System workflow

```
Upload file ─► Load & parse ─► Detect column types ─► Clean data ─► Apply filters
                                                                       │
          ┌──────────────────────┬──────────────────────┬──────────────┴──────┐
          ▼                      ▼                      ▼                     ▼
   Summary statistics    Automatic insights      Interactive charts    Advanced analysis
          └──────────────────────┴──────────┬───────────┴─────────────────────┘
                                            ▼
                               Export (CSV / Excel / HTML report)
```

---

## 6. Methods used

- **Outlier detection**: Tukey IQR rule; values outside `[Q1 − 1.5·IQR, Q3 + 1.5·IQR]` are flagged.
- **Correlation**: Pearson (linear), Spearman (rank) and Kendall (concordance) coefficients.
- **Distribution shape**: skewness; |skew| < 0.5 is treated as roughly symmetric.
- **Trend**: compares the mean of the first and second half of the time period; a 3-period moving average is drawn on the trend chart.
- **Missing values**: drop rows, or fill with mean, median or mode.

---

## 7. Future enhancements

- Database and Google Sheets connectors
- Forecasting with machine learning (ARIMA / Prophet)
- User login and saved dashboards
- Natural-language questions about the data

## User accounts and private workspaces

* **Sign in / Create account**: each user has their own account. Passwords are stored only as salted
  PBKDF2-SHA256 hashes (200,000 iterations), never as plain text.
* **Private data**: every uploaded file is saved to the signed-in user's **My datasets** list
  (SQLite, `data/datapulse.db`). All queries are filtered by the owner's id, so users never see each other's data.
* **Reopen later**: when you sign in, your most recent dataset opens automatically. Any saved dataset can be
  reopened or deleted from **Upload Data → My datasets**.
* **Start fresh**: in the user menu and on the Upload page. It clears the active data, filters, column types,
  saved charts and settings so you start from a clean workspace (saved datasets are kept).
* **Delete all my data**: under *Danger zone*, after a confirmation tick; permanently removes all of your saved datasets.
* Refreshing the browser ends the session; sign in again to continue where you left off.

## Deploy free on Render

The repository includes `render.yaml` (start command, health check, free plan) and `.python-version` (Python 3.13).

1. Push this folder to a GitHub repository (`data/` is git-ignored, so no real accounts are uploaded).
2. On [render.com](https://render.com) choose **New + → Blueprint**, connect the repository and click **Apply**.
3. When the build finishes, open the `https://<name>.onrender.com` link.

Free-plan notes: the service sleeps after ~15 minutes without visitors (first visit then takes ~30–60 s),
and the disk is temporary: user accounts and saved datasets are reset whenever the service restarts or redeploys.
"# autoinsight-dashboard" 
