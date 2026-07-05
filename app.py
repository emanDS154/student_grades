"""
Student Grades Data Cleaning Tool
----------------------------------
M-Tech Data Science - Week 1 Project
Registration Task: Raw grade data with missing values, outliers, duplicates.
Clean it: handle missing values, detect outliers, remove duplicates.

GUI: Tkinter
Data Science Concept: Data Cleaning with Pandas

How AI was used: Claude was used to help scaffold the Tkinter GUI structure
and the pandas cleaning functions. All logic was reviewed and understood
before use, and the dataset/business rules were adapted for this task.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import numpy as np
import os


class StudentGradesCleanerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Grades Data Cleaning Tool")
        self.root.geometry("1000x650")
        self.root.configure(bg="#f4f6f7")

        self.df_raw = None       # original loaded data
        self.df_clean = None     # working / cleaned data
        self.file_path = None

        self.MIN_VALID_MARKS = 0
        self.MAX_VALID_MARKS = 100

        self._build_ui()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        # Title bar
        title_frame = tk.Frame(self.root, bg="#154360", height=60)
        title_frame.pack(fill="x")
        tk.Label(
            title_frame,
            text="🎓 Student Grades Data Cleaning Tool",
            font=("Segoe UI", 18, "bold"),
            bg="#154360",
            fg="white",
            pady=12,
        ).pack()

        # Button toolbar
        toolbar = tk.Frame(self.root, bg="#f4f6f7", pady=10)
        toolbar.pack(fill="x")

        btn_style = {"font": ("Segoe UI", 10, "bold"), "width": 20, "height": 1, "bd": 0}

        tk.Button(toolbar, text="📂 Load CSV", bg="#2874a6", fg="white",
                   command=self.load_csv, **btn_style).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(toolbar, text="🧹 Handle Missing Values", bg="#1e8449", fg="white",
                   command=self.handle_missing, **btn_style).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(toolbar, text="🗑 Remove Duplicates", bg="#b9770e", fg="white",
                   command=self.remove_duplicates, **btn_style).grid(row=0, column=2, padx=5, pady=5)
        tk.Button(toolbar, text="⚠ Fix Outliers", bg="#943126", fg="white",
                   command=self.fix_outliers, **btn_style).grid(row=0, column=3, padx=5, pady=5)
        tk.Button(toolbar, text="💾 Save Cleaned CSV", bg="#6c3483", fg="white",
                   command=self.save_csv, **btn_style).grid(row=0, column=4, padx=5, pady=5)
        tk.Button(toolbar, text="↺ Reset", bg="#7b7d7d", fg="white",
                   command=self.reset_data, **btn_style).grid(row=0, column=5, padx=5, pady=5)

        # Summary panel
        self.summary_var = tk.StringVar(value="No file loaded yet.")
        summary_label = tk.Label(
            self.root, textvariable=self.summary_var, justify="left",
            font=("Consolas", 10), bg="#eaeded", anchor="w", padx=10, pady=8
        )
        summary_label.pack(fill="x", padx=10, pady=(0, 8))

        # Data table (Treeview)
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.tree = ttk.Treeview(table_frame, show="headings")
        vsb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Status bar
        self.status_var = tk.StringVar(value="Ready.")
        tk.Label(self.root, textvariable=self.status_var, bd=1, relief="sunken",
                 anchor="w", bg="#dcdde1").pack(fill="x", side="bottom")

    # -------------------------------------------------------------- actions
    def load_csv(self):
        path = filedialog.askopenfilename(
            title="Select raw student grades CSV",
            filetypes=[("CSV files", "*.csv")]
        )
        if not path:
            return
        try:
            self.df_raw = pd.read_csv(path)
            self.df_clean = self.df_raw.copy()
            self.file_path = path
            self.status_var.set(f"Loaded: {os.path.basename(path)}")
            self._refresh_table(self.df_clean)
            self._update_summary()
        except Exception as e:
            messagebox.showerror("Error loading file", str(e))

    def handle_missing(self):
        if self.df_clean is None:
            return self._warn_no_data()

        before = self.df_clean.isnull().sum().sum()

        # Numeric columns -> fill with column median (robust to outliers)
        numeric_cols = self.df_clean.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if self.df_clean[col].isnull().any():
                median_val = self.df_clean[col].median()
                self.df_clean[col] = self.df_clean[col].fillna(median_val)

        # Text columns -> fill with 'Unknown'
        text_cols = self.df_clean.select_dtypes(include=["object"]).columns
        for col in text_cols:
            self.df_clean[col] = self.df_clean[col].fillna("Unknown")

        after = self.df_clean.isnull().sum().sum()
        self.status_var.set(f"Missing values fixed: {before} -> {after} (filled with median/'Unknown')")
        self._refresh_table(self.df_clean)
        self._update_summary()

    def remove_duplicates(self):
        if self.df_clean is None:
            return self._warn_no_data()

        before = len(self.df_clean)
        self.df_clean = self.df_clean.drop_duplicates().reset_index(drop=True)
        after = len(self.df_clean)
        self.status_var.set(f"Duplicates removed: {before - after} rows dropped ({before} -> {after})")
        self._refresh_table(self.df_clean)
        self._update_summary()

    def fix_outliers(self):
        if self.df_clean is None:
            return self._warn_no_data()
        if "Marks" not in self.df_clean.columns:
            messagebox.showinfo("Info", "No 'Marks' column found for outlier check.")
            return

        mask = (self.df_clean["Marks"] < self.MIN_VALID_MARKS) | \
               (self.df_clean["Marks"] > self.MAX_VALID_MARKS)
        outlier_count = mask.sum()

        if outlier_count > 0:
            median_valid = self.df_clean.loc[~mask, "Marks"].median()
            self.df_clean.loc[mask, "Marks"] = median_valid

        self.status_var.set(f"Outliers fixed: {outlier_count} invalid Marks values replaced with median")
        self._refresh_table(self.df_clean)
        self._update_summary()

    def save_csv(self):
        if self.df_clean is None:
            return self._warn_no_data()
        path = filedialog.asksaveasfilename(
            title="Save cleaned CSV",
            defaultextension=".csv",
            initialfile="cleaned_data.csv",
            filetypes=[("CSV files", "*.csv")]
        )
        if not path:
            return
        self.df_clean.to_csv(path, index=False)
        messagebox.showinfo("Saved", f"Cleaned dataset saved to:\n{path}")
        self.status_var.set(f"Saved cleaned data to {os.path.basename(path)}")

    def reset_data(self):
        if self.df_raw is None:
            return self._warn_no_data()
        self.df_clean = self.df_raw.copy()
        self.status_var.set("Reset to original raw data.")
        self._refresh_table(self.df_clean)
        self._update_summary()

    # -------------------------------------------------------------- helpers
    def _warn_no_data(self):
        messagebox.showwarning("No data", "Please load a CSV file first.")

    def _refresh_table(self, df):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = list(df.columns)
        for col in df.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=110, anchor="center")

        for _, row in df.head(300).iterrows():  # limit rows shown for performance
            self.tree.insert("", "end", values=list(row))

    def _update_summary(self):
        if self.df_clean is None:
            self.summary_var.set("No file loaded yet.")
            return

        total_rows = len(self.df_clean)
        total_missing = int(self.df_clean.isnull().sum().sum())
        total_dupes = int(self.df_clean.duplicated().sum())

        outlier_count = 0
        if "Marks" in self.df_clean.columns:
            outlier_count = int((
                (self.df_clean["Marks"] < self.MIN_VALID_MARKS) |
                (self.df_clean["Marks"] > self.MAX_VALID_MARKS)
            ).sum())

        summary = (
            f"Rows: {total_rows}   |   Missing values: {total_missing}   |   "
            f"Duplicate rows: {total_dupes}   |   Marks outliers: {outlier_count}"
        )
        self.summary_var.set(summary)


def main():
    root = tk.Tk()
    app = StudentGradesCleanerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
