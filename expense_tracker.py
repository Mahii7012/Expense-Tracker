"""
Smart Expense Tracker
File: expense_tracker.py
No names/credits included.
Dependencies: Python 3.8+, matplotlib
Run: python expense_tracker.py
Data file: expenses.csv (created automatically)
"""
import csv
import os
import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import matplotlib
matplotlib.use("TkAgg")
from matplotlib import style
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from collections import defaultdict

DATAFILE = "expenses.csv"
FIELDNAMES = ["id", "date", "category", "amount", "description"]

def ensure_datafile():
   if not os.path.exists(DATAFILE):
       with open(DATAFILE, "w", newline='') as f:
           writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
           writer.writeheader()

def load_expenses():
   ensure_datafile()
   rows = []
   with open(DATAFILE, newline='') as f:
       reader = csv.DictReader(f)
       for r in reader:
           try:
               r['amount'] = float(r['amount'])
           except:
               r['amount'] = 0.0
           rows.append(r)
   return rows

def save_expenses(rows):
   with open(DATAFILE, "w", newline='') as f:
       writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
       writer.writeheader()
       for r in rows:
           writer.writerow({
               "id": r["id"],
               "date": r["date"],
               "category": r["category"],
               "amount": r["amount"],
               "description": r["description"]
           })

def next_id(rows):
   if not rows:
       return "1"
   return str(max(int(r["id"]) for r in rows if r["id"].isdigit()) + 1)

def add_expense_record(date_str, category, amount, description):
   rows = load_expenses()
   rid = next_id(rows)
   rows.append({"id": rid, "date": date_str, "category": category, "amount": float(amount), "description": description})
   save_expenses(rows)
   return rid

def delete_expense_record(rid):
   rows = load_expenses()
   rows = [r for r in rows if r["id"] != str(rid)]
   save_expenses(rows)

def get_monthly_summary():
   rows = load_expenses()
   summary = defaultdict(float)
   for r in rows:
       try:
           dt = datetime.datetime.strptime(r["date"], "%Y-%m-%d")
       except:
           continue
       key = f"{dt.year}-{dt.month:02d}"
       summary[key] += float(r["amount"])
   # sort by key
   return dict(sorted(summary.items()))

def get_category_summary():
   rows = load_expenses()
   summary = defaultdict(float)
   for r in rows:
       summary[r["category"]] += float(r["amount"])
   return dict(sorted(summary.items(), key=lambda x: x[1], reverse=True))

# -------------------- GUI --------------------
import tkinter.font as tkfont
# Try using ttkbootstrap (modern, colorful themes). Fallback to custom ttk styling.
try:
    import importlib
    tb = importlib.import_module("ttkbootstrap")
    TB_AVAILABLE = True
    TB_THEME = "minty"   # try: "minty", "cosmo", "flatly", "superhero", "litera", "solar"
except ModuleNotFoundError:
    tb = None
    TB_AVAILABLE = False
    TB_THEME = None
class ExpenseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Expense Tracker")

        # fonts
        try:
            self.base_font = tkfont.nametofont("TkDefaultFont")
        except Exception:
            self.base_font = tkfont.Font(family="Helvetica", size=10)
        self.small_font = tkfont.Font(family=self.base_font.actual('family'), size=9)
        self.header_font = tkfont.Font(family=self.base_font.actual('family'), size=14, weight="bold")

        #add seperator lines
        try:
            gs = ttk.Style()
            gs.configure("Treeview.Item", borderwidth=1, relief="solid", bordercolor="#d3d3d3")
        except Exception:
            pass

        # UI base styling — if ttkbootstrap not available, apply a colorful fallback
        if not TB_AVAILABLE:
            try:
                s = ttk.Style()
                s.theme_use('clam')
                # colorful fallback style tweaks
                s.configure("TFrame", background="#f2fbff")
                s.configure("TLabel", background="#f2fbff", foreground="#0b2545")
                s.configure("TLabelframe", background="#e8f8ff", foreground="#0b2545")
                s.configure("TLabelframe.Label", background="#e8f8ff", foreground="#0b2545", font=('Helvetica', 10, 'bold'))
                s.configure("TButton", foreground="#ffffff", background="#ff6b6b", padding=6)
                s.map("TButton", background=[("active", "#ff4c4c")])
                s.configure("Treeview", fieldbackground="#ffffff", background="#ffffff", foreground="#1b1b1b")
            except Exception:
                pass

        # build UI and populate
        self.create_widgets()
        self.populate_table()

    def create_widgets(self):
        frame = ttk.Frame(self.root, padding=8)

        # place the main frame and allow it to expand with the window
        frame.grid(row=0, column=0, sticky="nsew")
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        # let the table area grow inside the frame when window is expanded
        frame.grid_rowconfigure(4, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        # Header
        header = ttk.Frame(frame, padding=(4, 8))
        header.grid(row=0, column=0, sticky="ew")
        ttk.Label(header, text="Smart Expense Tracker", font=self.header_font).pack(anchor="w")
        ttk.Separator(frame, orient="horizontal").grid(row=1, column=0, sticky="ew", pady=(4, 8))

        # Search / Toolbar
        toolbar = ttk.Frame(frame, padding=(0, 6))
        toolbar.grid(row=2, column=0, sticky="ew")
        self.search_var = tk.StringVar()
        ttk.Entry(toolbar, textvariable=self.search_var, width=30).pack(side="left", padx=(0, 6))
        ttk.Button(toolbar, text="Search", command=self.filter_table).pack(side="left")
        ttk.Button(toolbar, text="Clear", command=lambda: [self.search_var.set(''), self.populate_table()]).pack(side="left", padx=(6, 0))
        ttk.Button(toolbar, text="Refresh", command=self.populate_table).pack(side="left", padx=(6, 0))

        # Input Area
        input_frame = ttk.LabelFrame(frame, text="Add Expense", padding=8)
        input_frame.grid(row=3, column=0, sticky="ew")

        ttk.Label(input_frame, text="Date (YYYY-MM-DD):").grid(row=0, column=0, sticky="w")
        self.date_var = tk.StringVar(value=datetime.date.today().isoformat())
        ttk.Entry(input_frame, textvariable=self.date_var, width=15).grid(row=0, column=1, sticky="w")

        ttk.Label(input_frame, text="Category:").grid(row=0, column=2, sticky="w", padx=(10, 0))
        self.cat_var = tk.StringVar(value="Misc")
        ttk.Entry(input_frame, textvariable=self.cat_var, width=15).grid(row=0, column=3, sticky="w")

        ttk.Label(input_frame, text="Amount:").grid(row=1, column=0, sticky="w", pady=(6, 0))
        self.amount_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.amount_var, width=15).grid(row=1, column=1, sticky="w", pady=(6, 0))

        ttk.Label(input_frame, text="Description:").grid(row=1, column=2, sticky="w", padx=(10, 0), pady=(6, 0))
        self.desc_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.desc_var, width=30).grid(row=1, column=3, sticky="w", pady=(6, 0))

        ttk.Button(input_frame, text="Add Expense", command=self.add_expense).grid(row=2, column=0, pady=(8, 0))
        ttk.Button(input_frame, text="Clear Fields", command=self.clear_fields).grid(row=2, column=1, pady=(8, 0))

        # Table Area
        table_frame = ttk.LabelFrame(frame, text="Expenses", padding=8)
        table_frame.grid(row=4, column=0, sticky="nsew", pady=(8, 0))
        
        # Configure grid for table frame
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(table_frame, columns=FIELDNAMES, show="headings", height=10)
        self.tree.grid(row=0, column=0, sticky="nsew")

        # --- FIX START: This adds the text to the headers ---
        for col in FIELDNAMES:
            self.tree.heading(col, text=col.capitalize()) # Sets text to Id, Date, etc.
            # Optional: adjust column widths
            if col == "id":
                self.tree.column(col, width=40, anchor="center")
            elif col == "date":
                self.tree.column(col, width=90, anchor="center")
            elif col == "amount":
                self.tree.column(col, width=80, anchor="e") # 'e' is right-align
            else:
                self.tree.column(col, width=150, anchor="w")
        # --- FIX END ---

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Style Treeview row colors
        self.tree.tag_configure('oddrow', background='#f8f8ff')
        self.tree.tag_configure('evenrow', background='#ffffff')

        # Buttons Row
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=5, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(btn_frame, text="Delete Selected", command=self.delete_selected).grid(row=0, column=0)
        ttk.Button(btn_frame, text="Monthly Summary (Plot)", command=self.plot_monthly).grid(row=0, column=1, padx=6)
        ttk.Button(btn_frame, text="Category Pie Chart", command=self.plot_category).grid(row=0, column=2, padx=6)
        ttk.Button(btn_frame, text="Export CSV As...", command=self.export_csv).grid(row=0, column=3, padx=6)
        ttk.Button(btn_frame, text="Import CSV...", command=self.import_csv).grid(row=0, column=4, padx=6)

        # Status Bar
        self.status_var = tk.StringVar(value="Ready")
        status = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w", padding=4)
        status.grid(row=1, column=0, sticky="ew")
        self.root.grid_rowconfigure(1, weight=0)

    def filter_table(self):
        term = self.search_var.get().strip().lower()
        if not term:
            self.populate_table()
            return
        rows = load_expenses()
        filt = [r for r in rows if term in r.get("category", "").lower() or term in r.get("description", "").lower()]
        for i in self.tree.get_children():
            self.tree.delete(i)
        toggle = 0
        for r in filt:
            tag = 'oddrow' if toggle % 2 == 0 else 'evenrow'
            self.tree.insert("", "end", values=(r["id"], r["date"], r["category"], f'{float(r["amount"]):.2f}', r["description"]), tags=(tag,))
            toggle += 1
        self.status_var.set(f"Showing {len(filt)} / {len(rows)}")

    def clear_fields(self):
        self.date_var.set(datetime.date.today().isoformat())
        self.cat_var.set("Misc")
        self.amount_var.set("")
        self.desc_var.set("")

    def add_expense(self):
        date_str = self.date_var.get().strip()
        cat = self.cat_var.get().strip() or "Misc"
        amt = self.amount_var.get().strip()
        desc = self.desc_var.get().strip()
        if not amt:
            messagebox.showwarning("Validation", "Please enter an amount")
            return
        try:
            a = float(amt)
            datetime.datetime.strptime(date_str, "%Y-%m-%d")
        except Exception as e:
            messagebox.showerror("Validation", f"Invalid input: {e}")
            return
        rid = add_expense_record(date_str, cat, a, desc)
        self.populate_table()
        self.clear_fields()
        messagebox.showinfo("Success", f"Expense added with ID {rid}")

    def populate_table(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = load_expenses()
        toggle = 0
        for r in rows:
            tag = 'oddrow' if toggle % 2 == 0 else 'evenrow'
            self.tree.insert("", "end", values=(r["id"], r["date"], r["category"], f'{float(r["amount"]):.2f}', r["description"]), tags=(tag,))
            toggle += 1
        self.status_var.set(f"{len(rows)} records")

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Delete", "Select a record to delete")
            return
        vals = self.tree.item(sel[0])["values"]
        rid = vals[0]
        if messagebox.askyesno("Confirm", f"Delete record ID {rid}?"):
            delete_expense_record(rid)
            self.populate_table()

    def plot_monthly(self):
        summary = get_monthly_summary()
        if not summary:
            messagebox.showinfo("Plot", "No data to plot.")
            return
        keys = list(summary.keys())
        vals = list(summary.values())
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.plot(keys, vals, marker="o")
        ax.set_title("Monthly Expense Trend")
        ax.set_xlabel("Month")
        ax.set_ylabel("Amount")
        ax.grid(True)
        self.show_plot_in_window(fig, "Monthly Expense Trend")

    def plot_category(self):
        summary = get_category_summary()
        if not summary:
            messagebox.showinfo("Plot", "No data to plot.")
            return
        labels = list(summary.keys())
        sizes = list(summary.values())
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
        ax.axis('equal')
        ax.set_title("Expenses by Category")
        self.show_plot_in_window(fig, "Expenses by Category")

    def show_plot_in_window(self, fig, title):
        win = tk.Toplevel(self.root)
        win.title(title)
        canvas = FigureCanvasTkAgg(fig, master=win)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        toolbar_frame = ttk.Frame(win)
        toolbar_frame.pack()
        ttk.Button(toolbar_frame, text="Save Plot", command=lambda: self.save_plot(fig)).pack(side="left")

    def save_plot(self, fig):
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
        if path:
            fig.savefig(path)
            messagebox.showinfo("Saved", f"Plot saved to {path}")

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if path:
            rows = load_expenses()
            with open(path, "w", newline='') as f:
                writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
                writer.writeheader()
                for r in rows:
                    writer.writerow(r)
            messagebox.showinfo("Export", f"Exported to {path}")

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if not path:
            return
        try:
            with open(path, newline='') as f:
                reader = csv.DictReader(f)
                rows = []
                for r in reader:
                    if not r.get("date") or not r.get("amount"):
                        continue
                    rows.append({"id": r.get("id", ""), "date": r["date"], "category": r.get("category", "Misc"),
                                 "amount": float(r["amount"]), "description": r.get("description", "")})
                current = load_expenses()
                maxid = max([int(x["id"]) for x in current if x["id"].isdigit()]) if current else 0
                for r in rows:
                    maxid += 1
                    r["id"] = str(maxid)
                save_expenses(current + rows)
            self.populate_table()
            messagebox.showinfo("Import", "Import completed")
        except Exception as e:
            messagebox.showerror("Import Error", str(e))

# -------------------- CLI fallback --------------------
def cli_menu():
   print("Smart Expense Tracker - CLI")
   ensure_datafile()
   while True:
       print("\nOptions:")
       print("1. Add expense")
       print("2. View all")
       print("3. Delete expense")
       print("4. Monthly summary (print)")
       print("5. Category summary (print)")
       print("6. Plot monthly (save file)")
       print("7. Plot category (save file)")
       print("0. Exit")
       choice = input("Enter choice: ").strip()
       if choice == "1":
           d = input("Date (YYYY-MM-DD) [today]: ").strip() or datetime.date.today().isoformat()
           cat = input("Category [Misc]: ").strip() or "Misc"
           amt = input("Amount: ").strip()
           desc = input("Description: ").strip()
           add_expense_record(d, cat, float(amt), desc)
           print("Added.")
       elif choice == "2":
           rows = load_expenses()
           for r in rows:
               print(r)
       elif choice == "3":
           rid = input("ID to delete: ").strip()
           delete_expense_record(rid)
           print("Deleted if existed.")
       elif choice == "4":
           s = get_monthly_summary()
           for k,v in s.items():
               print(k, v)
       elif choice == "5":
           s = get_category_summary()
           for k,v in s.items():
               print(k, v)
       elif choice == "6":
           s = get_monthly_summary()
           if not s:
               print("No data.")
           else:
               keys = list(s.keys()); vals = list(s.values())
               plt.figure()
               plt.plot(keys, vals, marker='o')
               plt.title("Monthly Expense Trend")
               plt.xlabel("Month"); plt.ylabel("Amount")
               f = "monthly_trend.png"
               plt.savefig(f)
               print("Saved", f)
       elif choice == "7":
           s = get_category_summary()
           if not s:
               print("No data.")
           else:
               labels = list(s.keys())
               sizes = list(s.values())
               plt.figure()
               plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
               plt.axis('equal')
               plt.title("Expenses by Category")
               f = "category_pie.png"
               plt.savefig(f)
               print("Saved", f)
       elif choice == "0":
           print("Goodbye.")
           break
       else:
           print("Invalid choice.")
# -------------------- Main --------------------
if __name__ == "__main__":
    ensure_datafile()
    # Try to start GUI; if fails (no display), fallback to CLI
    try:
        # use ttkbootstrap window if available
        if TB_AVAILABLE:
            root = tb.Window(themename=TB_THEME)
        else:
            root = tk.Tk()
        root.geometry("900x600")
        app = ExpenseApp(root)
        root.mainloop()
    except Exception as e:
        print("GUI could not start, falling back to CLI. Error:", e)
        cli_menu()