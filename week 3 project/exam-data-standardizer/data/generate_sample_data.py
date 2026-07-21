"""
Generates 6 messy, department-style exam CSV files so the cleaning
pipeline has something realistic to work on.

Run once:
    python generate_sample_data.py
"""
import pandas as pd
import numpy as np
import os

np.random.seed(42)
HERE = os.path.dirname(os.path.abspath(__file__))

names = ["Ali Raza", "Sana Khan", "Bilal Ahmed", "Ayesha Noor", "Hamza Tariq",
         "Fatima Iqbal", "Usman Sheikh", "Zara Malik", "Omar Farooq", "Mahnoor Aslam"]

# ---------------------------------------------------------------
# 1. Computer Science Dept -> percentage, date DD-MM-YYYY
# ---------------------------------------------------------------
cs = pd.DataFrame({
    "StudentID": [f"CS{1000+i}" for i in range(10)],
    "StudentName": names,
    "ExamDate": ["12-05-2024", "13-05-2024", "12-05-2024", "14-05-2024", "12-05-2024",
                 "13-05-2024", "", "12-05-2024", "15-05-2024", "12-05-2024"],
    "Marks": [78, 65, np.nan, 91, 55, 102, 60, 45, 88, 70],   # 102 = invalid, NaN = missing
})
cs.to_csv(os.path.join(HERE, "cs_department.csv"), index=False)

# ---------------------------------------------------------------
# 2. Business Dept -> GPA (0-4.0), date MM/DD/YYYY
# ---------------------------------------------------------------
biz = pd.DataFrame({
    "Std_No": [f"BZ{2000+i}" for i in range(10)],
    "Name": names,
    "Date": ["05/12/2024", "05/13/2024", "05/12/2024", "05/14/2024", "05/12/2024",
             "05/13/2024", "05/12/2024", "05/12/2024", "05/15/2024", "05/12/2024"],
    "Score": [3.4, 2.8, 3.9, np.nan, 4.5, 2.1, 3.0, 1.9, 3.6, 2.5],  # 4.5 invalid (>4.0)
})
biz.to_csv(os.path.join(HERE, "business_department.csv"), index=False)

# ---------------------------------------------------------------
# 3. Engineering Dept -> percentage, date YYYY/MM/DD
# ---------------------------------------------------------------
eng = pd.DataFrame({
    "Roll_Number": [f"EN{3000+i}" for i in range(10)],
    "Full_Name": names,
    "Exam_Date": ["2024/05/12", "2024/05/13", "2024/05/12", "2024/05/14", "2024/05/12",
                  "2024/05/13", "2024/05/12", "2024/05/12", "2024/05/15", "2024/05/12"],
    "Percentage": [66, 72, 80, 59, np.nan, 91, 40, -5, 85, 77],  # -5 invalid
})
eng.to_csv(os.path.join(HERE, "engineering_department.csv"), index=False)

# ---------------------------------------------------------------
# 4. Arts Dept -> letter grade, date DD/MM/YYYY
# ---------------------------------------------------------------
arts = pd.DataFrame({
    "ID": [f"AR{4000+i}" for i in range(10)],
    "StudentName": names,
    "TestDate": ["12/05/2024", "13/05/2024", "12/05/2024", "14/05/2024", "12/05/2024",
                 "13/05/2024", "12/05/2024", "12/05/2024", "15/05/2024", "12/05/2024"],
    "Grade": ["B", "C", "A", "F", "B+", "A-", "D", "Z", "B", "C+"],  # 'Z' invalid grade
})
arts.to_csv(os.path.join(HERE, "arts_department.csv"), index=False)

# ---------------------------------------------------------------
# 5. Science Dept -> marks/total fraction, date DD-Mon-YYYY
# ---------------------------------------------------------------
sci = pd.DataFrame({
    "StuID": [f"SC{5000+i}" for i in range(10)],
    "Name": names,
    "Date_of_Exam": ["12-May-2024", "13-May-2024", "12-May-2024", "14-May-2024", "12-May-2024",
                      "13-May-2024", "12-May-2024", "12-May-2024", "15-May-2024", "12-May-2024"],
    "Marks_Obtained": [45, 38, 50, np.nan, 30, 48, 20, 42, 47, 33],
    "Total_Marks": [50, 50, 50, 50, 50, 50, 50, 50, 50, 50],
})
sci.to_csv(os.path.join(HERE, "science_department.csv"), index=False)

# ---------------------------------------------------------------
# 6. Medical Dept -> percentage, date YYYY-MM-DD, has a duplicate row
# ---------------------------------------------------------------
med = pd.DataFrame({
    "MedStdID": [f"MD{6000+i}" for i in range(10)] + ["MD6000"],  # duplicate at the end
    "StudentFullName": names + ["Ali Raza"],
    "ExamDate": ["2024-05-12", "2024-05-13", "2024-05-12", "2024-05-14", "2024-05-12",
                 "2024-05-13", "2024-05-12", "2024-05-12", "2024-05-15", "2024-05-12", "2024-05-12"],
    "Percent_Score": [88, 91, 76, 60, 55, 70, 82, 95, np.nan, 67, 88],
})
med.to_csv(os.path.join(HERE, "medical_department.csv"), index=False)

print("Sample CSVs generated in:", HERE)
for f in os.listdir(HERE):
    if f.endswith(".csv"):
        print(" -", f)
