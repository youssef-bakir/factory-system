import tkinter as tk

from tkinter import ttk, messagebox, PhotoImage
import sqlite3
from datetime import datetime
import os

DB_NAME = "soul_factory.db"

STYLE = {
    "bg": "#f0f4f7",
    "fg": "#333333",
    "font": ("Segoe UI", 17, "bold"),
    "entry_bg": "#ffffff",
    "button_bg": "#2c3e50",
    "button_fg": "#ecf0f1",
    "highlight": "#2980b9"
    
}

def setup_database():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS pieces (
            code TEXT PRIMARY KEY,
            quantity INTEGER,
            price REAL
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS merchants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            balance REAL DEFAULT 0
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            merchant_id INTEGER,
            piece_code TEXT,
            quantity INTEGER,
            total REAL,
            date TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(merchant_id) REFERENCES merchants(id),
            FOREIGN KEY(piece_code) REFERENCES pieces(code)
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            merchant_id INTEGER,
            amount REAL,
            date TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(merchant_id) REFERENCES merchants(id)
        )
    """)
    conn.commit()
    conn.close()



class StyledFrame(ttk.Frame):
    def apply_style(self, widget, entry=False, button=False):
        widget.configure(font=STYLE["font"], background=STYLE["entry_bg"] if entry else STYLE["bg"],
                         foreground=STYLE["fg"])
        if button:
            widget.configure(background=STYLE["button_bg"], foreground=STYLE["button_fg"], relief="raised")
            widget.bind("<Enter>", lambda e: widget.config(bg=STYLE["highlight"]))
            widget.bind("<Leave>", lambda e: widget.config(bg=STYLE["button_bg"]))

def styled_entry(parent):
    entry = tk.Entry(
        parent,
        bg="#ffffff",           
        fg="#222222",           
        font=("Segoe UI", 25, "bold"),  
        relief="flat",         
        bd=1,
        highlightthickness=1,   
        highlightbackground="#cccccc",  
        highlightcolor="#4da6ff",      
        insertbackground="#222222",     
        justify="right"        
    )
    return entry



def styled_combobox(parent, values, width=20, default=None):
    outer = tk.Frame(parent, bg="#d6d6d6", padx=1, pady=1)  

    frame = tk.Frame(
        outer,
        bg="#f9f9f9",
        bd=0,
        padx=5,
        pady=5
    )


    combo = ttk.Combobox(
        frame,
        values=values,
        font=("Cairo", 25, "bold"),
        background="#ffffff",
        foreground="#222222",
        justify="right",
        height=20,
        exportselection=False,
        state="readonly",
        
        width=width
    )
    combo.pack()

    if default:
        combo.set(default)

    frame.pack()
    return outer, combo


def styled_label(parent, text):
    outer = tk.Frame(parent, bg="#d6d6d6", padx=1, pady=1)  

    frame = tk.Frame(
        outer,
        bg="#f9f9f9",         
        bd=0,
        padx=10,
        pady=6
    )
    
    label = tk.Label(
        frame,
        text=text,
        bg="#f9f9f9",
        fg="#2c3e50",         
        font=("cairo", 25, "bold"),
        anchor="e",
        justify="right"
    )
    label.pack()

    frame.pack()
    return outer



class PiecesTab(ttk.Frame):
    def __init__(self, parent, conn):
        super().__init__(parent)
        self.conn = conn
        self.c = self.conn.cursor()
        parent.add(self, text=" بيانات القطع الموجودة")
        

        styled_label(self, text="كود القطعة").grid(row=0, column=0)
        self.code_entry = styled_entry(self)
        self.code_entry.grid(row=0, column=1)


        styled_label(self, text="   الكمية   ").grid(row=1, column=0)
        self.qty_entry = styled_entry(self)
        self.qty_entry.grid(row=1, column=1)

        styled_label(self, text="   السعر   ").grid(row=2, column=0)
        self.price_entry = styled_entry(self)
        self.price_entry.grid(row=2, column=1)

        ttk.Button(self, text="إضافة القطعة", command=self.add_piece, style="Custom.TButton").grid(row=3, column=0, columnspan=2, pady=5)


        self.tree = ttk.Treeview(self, columns=("code", "qty", "price"), show="headings")
        self.tree.heading("code", text="الكود")
        self.tree.heading("qty", text="الكمية")
        self.tree.heading("price", text="السعر")
        self.tree.grid(row=4, column=0, columnspan=2, pady=10)

        self.load_data()

    def add_piece(self):
        code = self.code_entry.get()
        try:
            qty = int(self.qty_entry.get())
            price = float(self.price_entry.get())
        except ValueError:
            messagebox.showwarning("خطأ", "الكمية والسعر أرقام فقط")
            return

        if not code:
            messagebox.showwarning("خطأ", "يجب إدخال كود القطعة")
            return

        existing = self.c.execute("SELECT quantity FROM pieces WHERE code = ?", (code,)).fetchone()
        if existing:
            self.c.execute("UPDATE pieces SET quantity = quantity + ?, price = ? WHERE code = ?", (qty, price, code))
        else:
            self.c.execute("INSERT INTO pieces (code, quantity, price) VALUES (?, ?, ?)", (code, qty, price))
        self.conn.commit()
        self.load_data()
        self.code_entry.delete(0, tk.END)
        self.qty_entry.delete(0, tk.END)
        self.price_entry.delete(0, tk.END)

    def load_data(self):
        self.tree.delete(*self.tree.get_children())
        rows = self.c.execute("SELECT code, quantity, price FROM pieces").fetchall()
        for row in rows:
            self.tree.insert("", tk.END, values=row)


class MerchantsTab(ttk.Frame):
    def __init__(self, parent, conn):
        super().__init__(parent)
        self.conn = conn
        self.c = self.conn.cursor()
        parent.add(self, text="بيانات المكاتب")

        styled_label(self, text=" اسم المكتب").grid(row=0, column=0)
        self.name_entry = styled_entry(self)
        self.name_entry.grid(row=0, column=1)

        ttk.Button(self, text="إضافة مكتب", command=self.add_merchant, style="Custom.TButton").grid(row=1, column=0, columnspan=2, pady=5)
        
        self.tree = ttk.Treeview(self, columns=("name", "balance"), show="headings")
        self.tree.heading("name", text="المكتب")
        self.tree.column("#0", width=0, stretch=tk.NO)  
        self.tree.heading("balance", text="الرصيد عليه")
        
        self.tree.grid(row=2, column=0, columnspan=3, pady=20)
        self.tree.update()

        self.load_data()

    def add_merchant(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("خطأ", "الاسم مطلوب")
            return
        try:
            self.c.execute("INSERT INTO merchants (name) VALUES (?)", (name,))
            self.conn.commit()
            self.load_data()
            self.name_entry.delete(0, tk.END)

            # كدا بنعمل تحديث للقوايم في التابات التانية
            self.transactions_tab.load_merchants_and_pieces()
            self.payments_tab.load_merchants()
            # تحديث الكومبو بوكسات
            if hasattr(self.master.master, 'transactions_tab'):
                self.master.master.transactions_tab.load_merchants_and_pieces()
            if hasattr(self.master.master, 'payments_tab'):
                self.master.master.payments_tab.load_merchants()





        except sqlite3.IntegrityError:
            messagebox.showwarning("مكرر", "اسم التاجر موجود بالفعل")

    def load_data(self):
        self.tree.delete(*self.tree.get_children())
        rows = self.c.execute("SELECT name, balance FROM merchants").fetchall()
        for row in rows:
            self.tree.insert("", tk.END, values=row)


class TransactionsTab(ttk.Frame):
    def __init__(self, parent, conn, records_tab):
        super().__init__(parent)
        self.conn = conn
        self.records_tab = records_tab
        self.c = self.conn.cursor()
        parent.add(self, text="تسليم قطع")

        styled_label(self, text=" أسم المكتب ").grid(row=0, column=0)
        combo_frame, self.merchant_combo = styled_combobox(self, values=[])  

        combo_frame.grid(row=0, column=1)

        styled_label(self, text="     الكود    ").grid(row=1, column=0)
        piece_combo_frame, self.piece_combo = styled_combobox(self, values=[])  
        piece_combo_frame.grid(row=1, column=1)


        styled_label(self, text="     الكمية   ").grid(row=2, column=0)
        self.qty_entry = styled_entry(self)
        self.qty_entry.grid(row=2, column=1)

        styled_label(self, text="خصم (جنيه)").grid(row=3, column=0)
        self.discount_entry = styled_entry(self)
        self.discount_entry.grid(row=3, column=1)

        ttk.Button(self, text="تسليم", command=self.register_transaction ,style="Custom.TButton").grid(row=4, column=0, columnspan=2, pady=10)

        self.load_merchants_and_pieces()

    def load_merchants_and_pieces(self):
        merchants = self.c.execute("SELECT name FROM merchants").fetchall()
        self.merchant_combo['values'] = [m[0] for m in merchants]

        pieces = self.c.execute("SELECT code FROM pieces").fetchall()
        self.piece_combo['values'] = [p[0] for p in pieces]

    def register_transaction(self):
        merchant = self.merchant_combo.get()
        piece = self.piece_combo.get()
        try:
            qty = int(self.qty_entry.get())
            discount = float(self.discount_entry.get() or 0)
        except ValueError:
            messagebox.showwarning("خطأ", "أدخل بيانات صحيحة")
            return

        if not merchant or not piece or qty <= 0:
            messagebox.showwarning("خطأ", "كل الحقول مطلوبة")
            return

        merchant_id = self.c.execute("SELECT id FROM merchants WHERE name = ?", (merchant,)).fetchone()
        piece_data = self.c.execute("SELECT quantity, price FROM pieces WHERE code = ?", (piece,)).fetchone()

        if not merchant_id or not piece_data:
            messagebox.showerror("خطأ", "البيانات غير موجودة")
            return

        stock_qty, price = piece_data
        if stock_qty < qty:
            messagebox.showerror("المخزون", "الكمية غير متوفرة في المخزون")
            return

        total = price * qty - discount

        self.c.execute("UPDATE pieces SET quantity = quantity - ? WHERE code = ?", (qty, piece))
        self.c.execute("UPDATE merchants SET balance = balance + ? WHERE id = ?", (total, merchant_id[0]))
        self.c.execute("INSERT INTO transactions (merchant_id, piece_code, quantity, total) VALUES (?, ?, ?, ?)",
                       (merchant_id[0], piece, qty, total))
        self.conn.commit()

        final_balance = self.c.execute("SELECT balance FROM merchants WHERE id = ?", (merchant_id[0],)).fetchone()[0]

        
        merchant_folder = f"invoices/{merchant}"
        os.makedirs(merchant_folder, exist_ok=True)

        now = datetime.now().strftime("%Y%m%d_%H%M%S")
        invoice_filename = f"{merchant_folder}/invoice_{now}.txt"
        with open(invoice_filename, "w", encoding="utf-8") as f:
            f.write(f"SOUL | نظام إدارة مصنع")
            f.write(f"\n01554209191")
            f.write(f"\n--------------------------\n")
            f.write(f"فاتورة تسليم\n")
            f.write(f"التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"اسم المكتب: {merchant}\n")
            f.write(f"--------------------------\n")
            f.write(f"كود القطعة: {piece}\n")
            f.write(f"الكمية: {qty}\n")
            f.write(f"سعر القطعة: {price} جنيه\n")
            f.write(f"الخصم: {discount} جنيه\n")
            f.write(f"الإجمالي: {total} جنيه\n")
            f.write(f"--------------------------\n")
            f.write(f"إجمالي الحساب: {final_balance} جنيه\n")
            f.write(f"--------------------------\n")
            
            f.write(f"--------------------------\n")
            f.write(f"سررنا بتعاملكم معنا\n")

        messagebox.showinfo("تم", f"تم تسليم القطع للمكتب \nالمبلغ الإجمالي بعد الخصم: {total} جنيه")

        self.qty_entry.delete(0, tk.END)
        self.discount_entry.delete(0, tk.END)
        self.load_merchants_and_pieces()
        self.records_tab.load_data()


class PaymentsTab(ttk.Frame):
    def __init__(self, parent, conn, records_tab):
        super().__init__(parent)
        self.conn = conn
        self.records_tab = records_tab
        self.c = self.conn.cursor()
        parent.add(self, text="استلام مبلغ")

        styled_label(self, text="    أسم المكتب  ").grid(row=0, column=0)
        merchant_combo_frame, self.merchant_combo = styled_combobox(self, values=[])  # ضيف القيم المناسبة هنا
        merchant_combo_frame.grid(row=0, column=1)


        styled_label(self, text="       المبلغ     ").grid(row=1, column=0)
        self.amount_entry = styled_entry(self)
        self.amount_entry.grid(row=1, column=1)

        ttk.Button(self, text="استلام", command=self.receive_payment, style="Custom.TButton").grid(row=2, column=0, columnspan=2, pady=10)

        self.load_merchants()

    def load_merchants(self):
        merchants = self.c.execute("SELECT name FROM merchants").fetchall()
        self.merchant_combo['values'] = [m[0] for m in merchants]

    def receive_payment(self):
        merchant = self.merchant_combo.get()
        try:
            amount = float(self.amount_entry.get())
        except ValueError:
            messagebox.showwarning("خطأ", "أدخل مبلغ صحيح")
            return

        if not merchant or amount <= 0:
            messagebox.showwarning("خطأ", "البيانات غير مكتملة")
            return

        merchant_id = self.c.execute("SELECT id FROM merchants WHERE name = ?", (merchant,)).fetchone()

        self.c.execute("UPDATE merchants SET balance = balance - ? WHERE id = ?", (amount, merchant_id[0]))
        self.c.execute("INSERT INTO transactions (merchant_id, piece_code, quantity, total) VALUES (?, ?, ?, ?)",
                       (merchant_id[0], "استلام مبلغ", 0, amount))
        self.c.execute("INSERT INTO payments (merchant_id, amount) VALUES (?, ?)", (merchant_id[0], amount))

        self.conn.commit()

        
        merchant_folder = f"invoices/{merchant}"
        os.makedirs(merchant_folder, exist_ok=True)

        now = datetime.now().strftime("%Y%m%d_%H%M%S")
        payment_filename = f"{merchant_folder}/payment_{now}.txt"
        with open(payment_filename, "w", encoding="utf-8") as f:
            f.write(f"استلام مبلغ\n")
            f.write(f"التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"المكتب: {merchant}\n")
            f.write(f"--------------------------\n")
            f.write(f"المبلغ: {amount} جنيه\n")
            f.write(f"--------------------------\n")
            messagebox.showinfo("تم", "تم تسجيل استلام المبلغ")

        self.amount_entry.delete(0, tk.END)
        self.load_merchants()
        self.records_tab.load_data()


class RecordsTab(ttk.Frame):
    def __init__(self, parent, conn):
        super().__init__(parent)
        self.conn = conn
        self.c = self.conn.cursor()
        parent.add(self, text="سجل المعاملات")

        self.tree = ttk.Treeview(self, columns=("merchant", "piece", "qty", "total", "date"), show="headings")
        for col, label in zip(self.tree["columns"], ["التاجر", "القطعة", "الكمية", "الإجمالي", "التاريخ"]):
            self.tree.heading(col, text=label)
        self.tree.pack(fill="both", expand=True)

        self.load_data()

    def load_data(self):
        rows = self.c.execute("""
            SELECT m.name, t.piece_code, t.quantity, t.total, t.date 
            FROM transactions t 
            JOIN merchants m ON t.merchant_id = m.id 
            ORDER BY t.date DESC
        """).fetchall()

        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", tk.END, values=row)


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.withdraw()
        self.title("SOUL | نظام إدارة المصنع")
        self.geometry("1100x700")
        try:
            self.iconphoto(True, PhotoImage(file="ico.png"))  # أو .ico
        except Exception as e:
            print("تعذر تحميل اللوجو:", e)
        
        
        style = ttk.Style()
        style.configure("Custom.TButton",
                        font=("Cairo", 15, "bold"),
                        foreground="white",
                        background="#0b3d91",
                        borderwidth=0,
                        padding=6)

        style.map("Custom.TButton",
                background=[("active", "#155abf")])
                
        self.geometry("1500x800")

        self.conn = sqlite3.connect(DB_NAME)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=STYLE["bg"])
        style.configure("TNotebook.Tab", font=STYLE["font"], padding=25)

        style.configure("Treeview", background="#ecf0f1", foreground="#2c3e50", rowheight=30, fieldbackground="#ecf0f1", font=STYLE["font"])
        style.map("Treeview", background=[('selected', '#2980b9')], foreground=[('selected', 'white')])
        style.configure("Treeview.Heading", background="#2c3e50", foreground="white", font=("Segoe UI", 25, "bold"))

        style.configure("TButton", font=STYLE["font"], background=STYLE["button_bg"], foreground=STYLE["button_fg"])
        style.map("TButton", background=[('active', STYLE["highlight"])], foreground=[('active', STYLE["button_fg"])])
        # هنا نستخدم الدالة لضبط الـ Combobox
        

        self.code_entry = tk.Entry(self)


        self.tab_control = ttk.Notebook(self)
        self.tab_control.pack(expand=1, fill='both')

        self.records_tab = RecordsTab(self.tab_control, self.conn)

        PiecesTab(self.tab_control, self.conn)
        MerchantsTab(self.tab_control, self.conn)
        TransactionsTab(self.tab_control, self.conn, self.records_tab)
        PaymentsTab(self.tab_control, self.conn, self.records_tab)

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.deiconify()
        
    def on_close(self):
        self.conn.close()
        self.destroy()


if __name__ == "__main__":
    setup_database()
    app = MainApp()
    app.mainloop()
