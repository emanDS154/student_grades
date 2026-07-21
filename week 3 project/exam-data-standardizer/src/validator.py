"""
validator.py
------------
Runs data-quality checks on the STANDARDIZED dataframe produced by cleaner.py.

Checks performed:
  1. Missing required fields (student_id, student_name, exam_date, standard_percentage)
  2. Out-of-range marks (standard_percentage must be between 0 and 100)
  3. Invalid / unparseable exam dates
  4. Duplicate student records (same student_id + department + exam_date)

Returns a flagged copy of the dataframe (adds an "issues" column) plus
a summary dict used by report.py.
"""

import pandas as pd


REQUIRED_FIELDS = ["student_id", "student_name", "exam_date", "standard_percentage"]


def validate(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = df.copy()
    df["issues"] = ""

    # ---- 1. Missing required fields ----
    for field in REQUIRED_FIELDS:
        missing_mask = df[field].isna() | (df[field].astype(str).str.strip() == "") | (df[field].astype(str) == "nan")
        df.loc[missing_mask, "issues"] += f"missing_{field};"

    # ---- 2. Out-of-range marks ----
    out_of_range_mask = df["standard_percentage"].notna() & (
        (df["standard_percentage"] < 0) | (df["standard_percentage"] > 100)
    )
    df.loc[out_of_range_mask, "issues"] += "out_of_range_marks;"

    # ---- 3. Invalid dates (already NaT/NaN from cleaner's errors="coerce") ----
    invalid_date_mask = df["exam_date"].isna() | (df["exam_date"].astype(str) == "nan")
    df.loc[invalid_date_mask, "issues"] += "invalid_date;"

    # ---- 4. Duplicate records ----
    dup_mask = df.duplicated(subset=["student_id", "department", "exam_date"], keep=False)
    df.loc[dup_mask, "issues"] += "duplicate_record;"

    df["is_clean"] = df["issues"] == ""

    # ---- Build summary ----
    summary = {
        "total_rows": len(df),
        "clean_rows": int(df["is_clean"].sum()),
        "flagged_rows": int((~df["is_clean"]).sum()),
        "missing_field_rows": int(df["issues"].str.contains("missing_").sum()),
        "out_of_range_rows": int(out_of_range_mask.sum()),
        "invalid_date_rows": int(invalid_date_mask.sum()),
        "duplicate_rows": int(dup_mask.sum()),
    }

    return df, summary


def summary_by_department(df: pd.DataFrame) -> pd.DataFrame:
    """Per-department breakdown of clean vs flagged rows - used in the QA report."""
    grouped = df.groupby("department").agg(
        total_rows=("student_id", "count"),
        clean_rows=("is_clean", "sum"),
    )
    grouped["flagged_rows"] = grouped["total_rows"] - grouped["clean_rows"]
    grouped["clean_pct"] = (grouped["clean_rows"] / grouped["total_rows"] * 100).round(1)
    return grouped.reset_index()


if __name__ == "__main__":
    # quick manual test
    import os
    from cleaner import load_config, clean_all_departments

    BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cfg = load_config(os.path.join(BASE, "config", "dept_config.yaml"))
    cleaned = clean_all_departments(cfg, os.path.join(BASE, "data"))
    flagged, summ = validate(cleaned)
    print(summ)
    print(summary_by_department(flagged))
