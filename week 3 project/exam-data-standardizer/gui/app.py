"""
app.py - University Exam Data Standardizer (Tkinter GUI)
----------------------------------------------------------
Run with:
    python app.py

What it does:
  1. Loads the department config (config/dept_config.yaml)
  2. Runs the config-driven cleaning pipeline on every department's CSV
     found in data/
  3. Shows a preview of the standardized dataset in a table
  4. Lets you save the cleaned CSV + the data-quality report
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# make sure we can import from ../src no matter where this is launched from
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))

from cleaner import load_config, clean_all_departments
from validator import validate, summary_by_department
from report import generate_text_report, save_reports


class ExamStandardizerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("University Exam Data Standardizer")
        self.geometry("1050x650")
        self.minsize(900, 550)

        self.config_path = os.path.join(BASE_DIR, "config", "dept_config.yaml")
        self.data_dir = os.path.join(BASE_DIR, "data")
        self.output_dir = os.path.join(BASE_DIR, "output")

        self.cleaned_df = None
        self.flagged_df = None
        self.summary = None
        self.dept_summary = None

        self._build_ui()

    # ------------------------------------------------------------------
    # UI LAYOUT
    # ------------------------------------------------------------------
    def _build_ui(self):
        top_frame = ttk.Frame(self, padding=10)
        top_frame.pack(fill="x")

        ttk.Label(top_frame, text="Config file:").grid(row=0, column=0, sticky="w")
        self.config_var = tk.StringVar(value=self.config_path)
        ttk.Entry(top_frame, textvariable=self.config_var, width=70).grid(row=0, column=1, padx=5)
        ttk.Button(top_frame, text="Browse", command=self._browse_config).grid(row=0, column=2)

        ttk.Label(top_frame, text="Data folder:").grid(row=1, column=0, sticky="w", pady=5)
        self.data_var = tk.StringVar(value=self.data_dir)
        ttk.Entry(top_frame, textvariable=self.data_var, width=70).grid(row=1, column=1, padx=5)
        ttk.Button(top_frame, text="Browse", command=self._browse_data_dir).grid(row=1, column=2)

        btn_frame = ttk.Frame(self, padding=(10, 0))
        btn_frame.pack(fill="x")
        ttk.Button(btn_frame, text="Run Cleaning Pipeline", command=self._run_pipeline).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Save Cleaned CSV", command=self._save_csv).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Save Quality Report", command=self._save_report).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Show Only Flagged Rows", command=self._toggle_flagged).pack(side="left", padx=5)

        self.show_flagged_only = False

        # status label
        self.status_var = tk.StringVar(value="Ready. Click 'Run Cleaning Pipeline' to start.")
        ttk.Label(self, textvariable=self.status_var, foreground="#0a6", padding=(10, 5)).pack(fill="x")

        # notebook (tabs): Preview / Summary
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=10, pady=5)

        # --- Preview tab ---
        preview_frame = ttk.Frame(nb)
        nb.add(preview_frame, text="Cleaned Data Preview")
        self.tree = ttk.Treeview(preview_frame, show="headings")
        vsb = ttk.Scrollbar(preview_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(preview_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        preview_frame.rowconfigure(0, weight=1)
        preview_frame.columnconfigure(0, weight=1)

        # --- Summary tab ---
        summary_frame = ttk.Frame(nb)
        nb.add(summary_frame, text="Data Quality Report")
        self.summary_text = tk.Text(summary_frame, wrap="none", font=("Consolas", 10))
        self.summary_text.pack(fill="both", expand=True, padx=5, pady=5)

    # ------------------------------------------------------------------
    # ACTIONS
    # ------------------------------------------------------------------
    def _browse_config(self):
        path = filedialog.askopenfilename(filetypes=[("YAML files", "*.yaml *.yml")])
        if path:
            self.config_var.set(path)

    def _browse_data_dir(self):
        path = filedialog.askdirectory()
        if path:
            self.data_var.set(path)

    def _run_pipeline(self):
        try:
            self.status_var.set("Running pipeline...")
            self.update_idletasks()

            cfg = load_config(self.config_var.get())
            cleaned = clean_all_departments(cfg, self.data_var.get())
            flagged, summary = validate(cleaned)
            dept_summary = summary_by_department(flagged)

            self.cleaned_df = cleaned
            self.flagged_df = flagged
            self.summary = summary
            self.dept_summary = dept_summary

            self._populate_table(flagged)
            self._populate_summary_text()

            self.status_var.set(
                f"Done. {summary['total_rows']} rows processed | "
                f"{summary['clean_rows']} clean | {summary['flagged_rows']} flagged."
            )
        except Exception as e:
            messagebox.showerror("Pipeline Error", str(e))
            self.status_var.set("Error occurred. See message box.")

    def _populate_table(self, df):
        self.tree.delete(*self.tree.get_children())
        display_df = df
        if self.show_flagged_only:
            display_df = df[~df["is_clean"]]

        self.tree["columns"] = list(display_df.columns)
        for col in display_df.columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="w")

        for _, row in display_df.iterrows():
            self.tree.insert("", "end", values=list(row))

    def _toggle_flagged(self):
        if self.flagged_df is None:
            messagebox.showinfo("No data", "Run the pipeline first.")
            return
        self.show_flagged_only = not self.show_flagged_only
        self._populate_table(self.flagged_df)

    def _populate_summary_text(self):
        report_str = generate_text_report(self.summary, self.dept_summary)
        self.summary_text.delete("1.0", tk.END)
        self.summary_text.insert(tk.END, report_str)

    def _save_csv(self):
        if self.flagged_df is None:
            messagebox.showinfo("No data", "Run the pipeline first.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile="cleaned_exam_data.csv",
            filetypes=[("CSV files", "*.csv")],
        )
        if path:
            self.flagged_df.to_csv(path, index=False)
            messagebox.showinfo("Saved", f"Cleaned data saved to:\n{path}")

    def _save_report(self):
        if self.summary is None:
            messagebox.showinfo("No data", "Run the pipeline first.")
            return
        folder = filedialog.askdirectory(title="Choose folder to save report")
        if folder:
            txt_path, csv_path = save_reports(self.summary, self.dept_summary, folder)
            messagebox.showinfo("Saved", f"Report saved:\n{txt_path}\n{csv_path}")


if __name__ == "__main__":
    app = ExamStandardizerApp()
    app.mainloop()
