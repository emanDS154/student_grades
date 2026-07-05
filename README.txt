# Student Grades Data Cleaning Tool

## Overview
This is a Tkinter desktop application that loads a raw student grades
CSV file and cleans it using Pandas. It handles three common real-world
data quality issues: missing values, duplicate rows, and outliers
(invalid marks outside the 0-100 range).

## Features
- Load a CSV file through a file dialog
- View the data in a scrollable table
- Handle missing values (fills numeric columns with the median,
  text columns with "Unknown")
- Remove duplicate rows
- Fix outliers (invalid Marks values are replaced with the median
  of valid marks)
- Save the cleaned dataset as a new CSV file
- Live summary showing row count, missing values, duplicate rows,
  and outliers remaining

## How to Run
1. Install Python 3.9 or later
2. Install required libraries:pip install pandas numpy

3. Run the application:
   python app.py
4. Click "Load CSV" and select `raw_data.csv`
5. Click "Handle Missing Values"
6. Click "Remove Duplicates"
7. Click "Fix Outliers"
8. Click "Save Cleaned CSV" to export the cleaned dataset

## Results
| Metric | Before Cleaning | After Cleaning |
|---|---|---|
| Rows | 106 | 100 |
| Missing values | 23 | 0 |
| Duplicate rows | 6 | 0 |
| Marks outliers | 5 | 0 |

## Project Structure
Student Project/
- app.py
- raw_data.csv
- cleaned_data.csv
- README.md

## Tools Used
- Python
- Pandas (data cleaning logic)
- NumPy
- Tkinter (GUI)

## How AI Was Used
Claude AI was used to help scaffold the initial Tkinter GUI layout and
explain the Pandas cleaning approach (median fill for missing values,
domain-based bounds check for outliers, drop_duplicates for duplicate
rows). The code was reviewed and tested before submission to make sure
the logic was fully understood.

## Limitations
- Missing value imputation uses a simple median-fill strategy; more
  advanced approaches (e.g. group-wise imputation) could be more accurate.
- Outlier detection uses fixed domain bounds (0-100) since Marks has a
  known valid range, rather than a statistical method like IQR/Z-score.