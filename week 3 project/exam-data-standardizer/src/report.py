"""
report.py
---------
Generates a human-readable data-quality report from the validation results.
Produces:
  - a plain-text report (quality_report.txt)
  - a per-department summary CSV (quality_summary.csv)
"""

import os
import pandas as pd
from datetime import datetime


def generate_text_report(summary: dict, dept_summary: pd.DataFrame) -> str:
    lines = []
    lines.append("=" * 60)
    lines.append("UNIVERSITY EXAM DATA - DATA QUALITY REPORT")
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 60)
    lines.append("")
    lines.append("OVERALL SUMMARY")
    lines.append("-" * 60)
    lines.append(f"Total records processed   : {summary['total_rows']}")
    lines.append(f"Clean records             : {summary['clean_rows']}")
    lines.append(f"Flagged records           : {summary['flagged_rows']}")
    lines.append(f"  - Missing required field : {summary['missing_field_rows']}")
    lines.append(f"  - Out-of-range marks     : {summary['out_of_range_rows']}")
    lines.append(f"  - Invalid / bad dates    : {summary['invalid_date_rows']}")
    lines.append(f"  - Duplicate records      : {summary['duplicate_rows']}")
    pct_clean = round(summary["clean_rows"] / summary["total_rows"] * 100, 1) if summary["total_rows"] else 0
    lines.append(f"Overall data quality      : {pct_clean}% clean")
    lines.append("")
    lines.append("PER-DEPARTMENT BREAKDOWN")
    lines.append("-" * 60)
    lines.append(dept_summary.to_string(index=False))
    lines.append("")
    lines.append("=" * 60)
    return "\n".join(lines)


def save_reports(summary: dict, dept_summary: pd.DataFrame, output_dir: str):
    os.makedirs(output_dir, exist_ok=True)

    text_report = generate_text_report(summary, dept_summary)
    txt_path = os.path.join(output_dir, "quality_report.txt")
    with open(txt_path, "w") as f:
        f.write(text_report)

    csv_path = os.path.join(output_dir, "quality_summary.csv")
    dept_summary.to_csv(csv_path, index=False)

    return txt_path, csv_path


if __name__ == "__main__":
    from cleaner import load_config, clean_all_departments
    from validator import validate, summary_by_department

    BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cfg = load_config(os.path.join(BASE, "config", "dept_config.yaml"))
    cleaned = clean_all_departments(cfg, os.path.join(BASE, "data"))
    flagged, summ = validate(cleaned)
    dept_summ = summary_by_department(flagged)

    txt_path, csv_path = save_reports(summ, dept_summ, os.path.join(BASE, "output"))
    print("Saved:", txt_path)
    print("Saved:", csv_path)
    print()
    print(generate_text_report(summ, dept_summ))
