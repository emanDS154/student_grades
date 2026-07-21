"""
cleaner.py
----------
Config-driven cleaning pipeline for university exam data.

Given a department's raw CSV + its config entry, this module:
  1. Renames columns to a standard schema
  2. Parses dates into a single standard format (YYYY-MM-DD)
  3. Converts marks (percentage / GPA / letter grade / fraction)
     into ONE common scale: standard_percentage (0-100)
  4. Tags each row with its source department

Standard output schema (for every department, no matter the source):
    student_id | student_name | department | exam_date | standard_percentage | raw_marks_value
"""

import pandas as pd
import numpy as np
import yaml
import os


# Letter-grade -> percentage midpoint mapping (adjust as needed)
LETTER_GRADE_MAP = {
    "A+": 97, "A": 93, "A-": 90,
    "B+": 87, "B": 83, "B-": 80,
    "C+": 77, "C": 73, "C-": 70,
    "D+": 67, "D": 63, "D-": 60,
    "F": 40,
}


def load_config(config_path: str) -> dict:
    """Load the YAML config describing every department's file format."""
    with open(config_path, "r") as f:
        return yaml.safe_load(f)


def _convert_marks(series: pd.Series, marks_type: str, total_series: pd.Series = None) -> pd.Series:
    """Convert a raw marks column into a 0-100 percentage scale."""
    series = series.copy()

    if marks_type == "percentage":
        return pd.to_numeric(series, errors="coerce")

    if marks_type == "gpa_4":
        numeric = pd.to_numeric(series, errors="coerce")
        return (numeric / 4.0) * 100

    if marks_type == "fraction":
        numeric = pd.to_numeric(series, errors="coerce")
        total = pd.to_numeric(total_series, errors="coerce")
        with np.errstate(divide="ignore", invalid="ignore"):
            pct = (numeric / total) * 100
        return pct

    if marks_type == "letter":
        return series.astype(str).str.strip().str.upper().map(LETTER_GRADE_MAP)

    raise ValueError(f"Unknown marks_type: {marks_type}")


def clean_department(dept_name: str, dept_config: dict, data_dir: str) -> pd.DataFrame:
    """
    Load + standardize a single department's CSV according to its config.
    Returns a DataFrame in the STANDARD SCHEMA (see module docstring).
    Invalid values are NOT dropped here - they are kept as NaN / flagged,
    so the validator can report on them.
    """
    filepath = os.path.join(data_dir, dept_config["file"])
    raw = pd.read_csv(filepath)

    standardized = pd.DataFrame()
    standardized["student_id"] = raw[dept_config["id_col"]].astype(str).str.strip()
    standardized["student_name"] = raw[dept_config["name_col"]].astype(str).str.strip()
    standardized["department"] = dept_name

    # ---- Date standardization ----
    standardized["exam_date"] = pd.to_datetime(
        raw[dept_config["date_col"]],
        format=dept_config["date_format"],
        errors="coerce",           # unparseable / blank dates -> NaT
    ).dt.strftime("%Y-%m-%d")

    # ---- Marks standardization ----
    total_series = raw[dept_config["total_marks_col"]] if dept_config.get("total_marks_col") else None
    standardized["standard_percentage"] = _convert_marks(
        raw[dept_config["marks_col"]], dept_config["marks_type"], total_series
    )

    # keep the original raw value too, useful for the QA report / audit trail
    standardized["raw_marks_value"] = raw[dept_config["marks_col"]]

    return standardized


def clean_all_departments(config: dict, data_dir: str) -> pd.DataFrame:
    """Run clean_department() for every department in the config and
    concatenate the results into one master standardized DataFrame."""
    frames = []
    for dept_name, dept_config in config.items():
        df = clean_department(dept_name, dept_config, data_dir)
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


if __name__ == "__main__":
    # Quick manual test: run `python cleaner.py` from the src/ folder
    BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cfg = load_config(os.path.join(BASE, "config", "dept_config.yaml"))
    result = clean_all_departments(cfg, os.path.join(BASE, "data"))
    print(result.head(15))
    print("\nShape:", result.shape)
