# University Exam Data Standardizer

**Roll No:** DS26008 | **Name:** Eman
**Week 3 — Core Data Science Tools (Phase 3)**
**Concept:** Config-driven Cleaning Pipeline | **GUI:** Tkinter | **Level:** Advanced

## Problem
Six university departments submit exam data in six different messy formats —
different column names, date formats, and marks scales (percentage / GPA /
letter grade / fraction). This project builds a **config-driven** pipeline
that cleans, standardizes, and validates all six into one common schema, and
produces a data-quality report — plus a Tkinter GUI to run it interactively.

## Project Structure
```
exam-data-standardizer/
├── data/                       # raw messy CSVs (6 departments) + generator script
├── config/
│   └── dept_config.yaml        # per-department column/date/marks mapping
├── src/
│   ├── cleaner.py               # standardizes each department's CSV
│   ├── validator.py             # missing/range/duplicate/date checks
│   └── report.py                # builds the data-quality report
├── gui/
│   └── app.py                   # Tkinter GUI
├── notebook/
│   └── analysis.ipynb           # full walkthrough notebook
├── output/                      # cleaned_exam_data.csv + quality_report.txt land here
└── requirements.txt
```

## How to Set Up in Anaconda

1. Open **Anaconda Prompt** (or Navigator's terminal).
2. Create and activate a fresh environment:
   ```bash
   conda create -n examproject python=3.10
   conda activate examproject
   ```
3. Move into the project folder and install dependencies:
   ```bash
   cd exam-data-standardizer
   pip install -r requirements.txt
   ```
   (Tkinter ships with Python already — no separate install needed.)

## How to Run

### Option A — Jupyter Notebook (full analysis)
```bash
cd notebook
jupyter notebook
```
Open `analysis.ipynb` and run all cells top to bottom. This shows the raw
messy data, the cleaning steps, validation results, and the final report.

### Option B — Tkinter GUI (interactive tool)
```bash
cd gui
python app.py
```
Then in the app:
1. Confirm (or browse to) the config file and data folder paths.
2. Click **Run Cleaning Pipeline**.
3. View the standardized data in the **Cleaned Data Preview** tab and the
   report in the **Data Quality Report** tab.
4. Use **Save Cleaned CSV** and **Save Quality Report** to export results.
5. Use **Show Only Flagged Rows** to inspect just the problematic records.

### Option C — Regenerate sample data (optional)
The 6 sample department CSVs already exist in `data/`. To regenerate them:
```bash
cd data
python generate_sample_data.py
```

## Standard Output Schema
Every department, regardless of its original format, is converted into:

| Column | Description |
|---|---|
| student_id | standardized student identifier |
| student_name | student's full name |
| department | source department tag |
| exam_date | standardized as YYYY-MM-DD |
| standard_percentage | all marks converted to a 0–100 scale |
| raw_marks_value | original marks value, kept for audit purposes |

## Adding a 7th Department (no code changes needed)
Just add a new block to `config/dept_config.yaml` describing that
department's column names, date format, and marks type. The pipeline
picks it up automatically.

## Data Quality Checks Performed
- Missing required fields (ID, name, date, marks)
- Out-of-range marks (outside 0–100 after conversion)
- Invalid / unparseable exam dates
- Duplicate student records (same ID + department + date)

## Deliverables Checklist (per submission guide)
- [x] Jupyter Notebook with full analysis (code + markdown)
- [x] Clean dataset + engineered feature file (CSV)
- [ ] Trained model file + evaluation report — Week 4
- [x] Interactive GUI (Tkinter)
- [x] GitHub repository with all code, data, documentation
- [ ] Project Report (PDF) — write up findings from `output/quality_report.txt`
- [ ] 3–5 minute presentation video — record yourself running the notebook + GUI
