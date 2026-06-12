import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

from file_processing import process_file
from db_ops import get_all_documents, search_documents


# ================================
# MAIN GUI CLASS
# ================================
class DocumentProcessorGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("Document Manager (Docify)")
        self.master.geometry("1200x750")

        self.selected_files = []

        self.create_widgets()

    # ================================
    # UI SETUP
    # ================================
    def create_widgets(self):
        self.notebook = ttk.Notebook(self.master)
        self.notebook.pack(fill="both", expand=True)

        self.process_frame = ttk.Frame(self.notebook)
        self.search_frame = ttk.Frame(self.notebook)

        self.notebook.add(self.process_frame, text="Process Files")
        self.notebook.add(self.search_frame, text="Search & Browse")

        self.create_process_tab()
        self.create_search_tab()

    # ================================
    # PROCESS TAB
    # ================================
    def create_process_tab(self):
        title = tk.Label(self.process_frame, text="Document Processor",
                         font=("Arial", 16, "bold"))
        title.pack(pady=10)

        btn_frame = ttk.Frame(self.process_frame)
        btn_frame.pack(pady=10)

        ttk.Button(btn_frame, text="Select Files", command=self.select_files).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Clear", command=self.clear_files).pack(side="left", padx=5)

        self.files_box = tk.Text(self.process_frame, height=8)
        self.files_box.pack(fill="x", padx=10)

        self.output_format = tk.StringVar(value="txt")

        ttk.Button(self.process_frame, text="Process Files",
                   command=self.process_files).pack(pady=10)

        self.result_box = tk.Text(self.process_frame, height=15)
        self.result_box.pack(fill="both", expand=True, padx=10, pady=10)

    # ================================
    # FILE HANDLING
    # ================================
    def select_files(self):
        files = filedialog.askopenfilenames()
        for f in files:
            self.selected_files.append((f, Path(f).stem, "", "", False))
        self.update_file_display()

    def clear_files(self):
        self.selected_files = []
        self.update_file_display()

    def update_file_display(self):
        self.files_box.delete("1.0", tk.END)
        for f in self.selected_files:
            self.files_box.insert(tk.END, f"{f[0]}\n")

    # ================================
    # PROCESS FILES
    # ================================
    def process_files(self):
        if not self.selected_files:
            messagebox.showwarning("Warning", "No files selected")
            return

        self.result_box.delete("1.0", tk.END)

        for file_path, name, tags, desc, force_ocr in self.selected_files:
            try:
                result = process_file(
                    file_path,
                    "txt",
                    name,
                    tags,
                    desc,
                    force_ocr
                )

                self.result_box.insert(tk.END, f"Processed: {name}\n")
                self.result_box.insert(tk.END, f"{result}\n\n")

            except Exception as e:
                self.result_box.insert(tk.END, f"Error: {e}\n")

    # ================================
    # SEARCH TAB
    # ================================
    def create_search_tab(self):
        top = ttk.Frame(self.search_frame)
        top.pack(fill="x", padx=10, pady=10)

        self.search_var = tk.StringVar()

        ttk.Label(top, text="Search:").pack(side="left")
        ttk.Entry(top, textvariable=self.search_var, width=40).pack(side="left", padx=5)

        ttk.Button(top, text="Search", command=self.run_search).pack(side="left", padx=5)
        ttk.Button(top, text="Show All", command=self.show_all).pack(side="left", padx=5)

        self.output_box = tk.Text(self.search_frame)
        self.output_box.pack(fill="both", expand=True, padx=10, pady=10)

    # ================================
    # SEARCH FUNCTIONS
    # ================================
    def run_search(self):
        query = self.search_var.get().strip()

        results = search_documents(query, "all")

        self.output_box.delete("1.0", tk.END)

        if not results:
            self.output_box.insert(tk.END, "No results found.\n")
            return

        for r in results:
            self.output_box.insert(
                tk.END,
                f"ID:{r[0]} | Name:{r[1]} | Path:{r[3]} | Words:{r[12]}\n"
            )

    def show_all(self):
        results = get_all_documents()

        self.output_box.delete("1.0", tk.END)

        for r in results:
            self.output_box.insert(
                tk.END,
                f"ID:{r[0]} | Name:{r[1]} | Path:{r[3]} | Words:{r[12]}\n"
            )


# ================================
# LAUNCH GUI
# ================================
def create_gui():
    root = tk.Tk()
    app = DocumentProcessorGUI(root)
    root.mainloop()


# ================================
# RUN DIRECTLY
# ================================
if __name__ == "__main__":
    print("Starting GUI...")
    create_gui()