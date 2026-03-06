import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import datetime

# Custom Color Palette Match
# White, Pink/Red, Grey
C_WHITE = "#FFFFFF"
C_RED = "#ED1B49"
C_GREY = "#808080"
C_LIGHT_GREY = "#E0E0E0"
C_DARK = "#333333"

def init_db():
    conn = sqlite3.connect("bank_system.db")
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    password TEXT,
                    role TEXT,
                    balance REAL
                )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sender TEXT,
                    receiver TEXT,
                    amount REAL,
                    date TEXT
                )''')
    cur.execute('''CREATE TABLE IF NOT EXISTS loans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT,
                    amount REAL,
                    status TEXT,
                    installments_count INTEGER,
                    paid_installments INTEGER,
                    installment_amount REAL
                )''')
    # Admin default
    cur.execute("SELECT * FROM users WHERE username='Bank1234'")
    if not cur.fetchone():
        cur.execute("INSERT INTO users (username, password, role, balance) VALUES ('Bank1234', '1234', 'admin', 0)")
    conn.commit()
    conn.close()

class RoundedButton(tk.Button):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.config(relief=tk.FLAT, bd=0, activebackground=C_GREY, activeforeground=C_WHITE)

class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Online Bank Management System")
        self.geometry("900x650")
        self.configure(bg=C_WHITE)
        self.current_user = None
        
        # UI Styling
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'), background=C_RED, foreground=C_WHITE)
        style.configure("Treeview", font=('Helvetica', 10), rowheight=25)
        
        init_db()
        self.show_login()

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def create_header(self, title):
        header = tk.Frame(self, bg=C_RED, height=60)
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)
        tk.Label(header, text=title, font=("Helvetica", 18, "bold"), bg=C_RED, fg=C_WHITE).pack(side=tk.LEFT, padx=20, pady=15)
        
        tk.Button(header, text="Logout", font=("Helvetica", 10, "bold"), bg=C_GREY, fg=C_WHITE, bd=0, command=self.show_login).pack(side=tk.RIGHT, padx=20, pady=15)

    def show_login(self):
        self.clear()
        self.current_user = None
        
        # Split screen visually
        left_frame = tk.Frame(self, bg=C_RED, width=450)
        left_frame.pack(side=tk.LEFT, fill=tk.Y)
        left_frame.pack_propagate(False)
        
        tk.Label(left_frame, text="Welcome To\nOur Bank", font=("Helvetica", 28, "bold"), bg=C_RED, fg=C_WHITE, justify=tk.LEFT).pack(pady=200, padx=40, anchor="w")
        
        right_frame = tk.Frame(self, bg=C_WHITE)
        right_frame.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH)
        
        login_box = tk.Frame(right_frame, bg=C_WHITE)
        login_box.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        
        tk.Label(login_box, text="Sign In", font=("Helvetica", 24, "bold"), bg=C_WHITE, fg=C_DARK).pack(pady=20)
        
        tk.Label(login_box, text="Username", font=("Helvetica", 12), bg=C_WHITE, fg=C_GREY).pack(anchor="w")
        username_entry = tk.Entry(login_box, font=("Helvetica", 14), bg=C_LIGHT_GREY, fg=C_DARK, relief=tk.FLAT)
        username_entry.pack(pady=5, ipadx=5, ipady=5, fill=tk.X)
        
        tk.Label(login_box, text="Password", font=("Helvetica", 12), bg=C_WHITE, fg=C_GREY).pack(anchor="w", pady=(10,0))
        password_entry = tk.Entry(login_box, show="*", font=("Helvetica", 14), bg=C_LIGHT_GREY, fg=C_DARK, relief=tk.FLAT)
        password_entry.pack(pady=5, ipadx=5, ipady=5, fill=tk.X)
        
        def login():
            u = username_entry.get()
            p = password_entry.get()
            conn = sqlite3.connect("bank_system.db")
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE username=? AND password=?", (u, p))
            user = cur.fetchone()
            conn.close()
            
            if user:
                self.current_user = {"id": user[0], "username": user[1], "role": user[3]}
                if user[3] == "admin":
                    self.show_admin_dash()
                else:
                    self.show_user_dash()
            else:
                messagebox.showerror("Error", "Invalid Credentials")

        RoundedButton(login_box, text="LOGIN", font=("Helvetica", 12, "bold"), bg=C_RED, fg=C_WHITE, width=20, command=login).pack(pady=30, ipady=5)

    def show_admin_dash(self):
        self.clear()
        self.create_header("Admin Dashboard")
        
        nav_frame = tk.Frame(self, bg=C_GREY, height=50)
        nav_frame.pack(fill=tk.X)
        
        content = tk.Frame(self, bg=C_WHITE)
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        def show_tab(tab_name):
            for w in content.winfo_children():
                w.destroy()
            if tab_name == "accounts":
                self.admin_accounts_tab(content)
            elif tab_name == "manage":
                self.admin_manage_tab(content)
            elif tab_name == "loans":
                self.admin_loans_tab(content)
        
        tk.Button(nav_frame, text="Open Accounts", font=("Arial", 11, "bold"), bg=C_GREY, fg=C_WHITE, bd=0, command=lambda: show_tab("accounts")).pack(side=tk.LEFT, padx=10, pady=10)
        tk.Button(nav_frame, text="Manage Users", font=("Arial", 11, "bold"), bg=C_GREY, fg=C_WHITE, bd=0, command=lambda: show_tab("manage")).pack(side=tk.LEFT, padx=10, pady=10)
        tk.Button(nav_frame, text="Approve Loans", font=("Arial", 11, "bold"), bg=C_GREY, fg=C_WHITE, bd=0, command=lambda: show_tab("loans")).pack(side=tk.LEFT, padx=10, pady=10)
        
        show_tab("accounts")

    def admin_accounts_tab(self, parent):
        tk.Label(parent, text="Open New User Account", font=("Helvetica", 16, "bold"), bg=C_WHITE, fg=C_DARK).pack(pady=10)
        
        form_frame = tk.Frame(parent, bg=C_LIGHT_GREY, padx=20, pady=20)
        form_frame.pack(pady=10)
        
        tk.Label(form_frame, text="Username", bg=C_LIGHT_GREY).grid(row=0, column=0, pady=10, padx=10, sticky="e")
        u_entry = tk.Entry(form_frame, font=("Arial", 12))
        u_entry.grid(row=0, column=1)
        
        tk.Label(form_frame, text="Password", bg=C_LIGHT_GREY).grid(row=1, column=0, pady=10, padx=10, sticky="e")
        p_entry = tk.Entry(form_frame, font=("Arial", 12))
        p_entry.grid(row=1, column=1)
        
        tk.Label(form_frame, text="Initial Deposit", bg=C_LIGHT_GREY).grid(row=2, column=0, pady=10, padx=10, sticky="e")
        dep_entry = tk.Entry(form_frame, font=("Arial", 12))
        dep_entry.grid(row=2, column=1)
        dep_entry.insert(0, "0")
        
        def create_acc():
            u = u_entry.get()
            p = p_entry.get()
            try:
                bal = float(dep_entry.get())
            except:
                messagebox.showerror("Error", "Invalid deposit amount")
                return
            if not u or not p:
                messagebox.showerror("Error", "Fields cannot be empty")
                return
            try:
                conn = sqlite3.connect("bank_system.db")
                cur = conn.cursor()
                cur.execute("INSERT INTO users (username, password, role, balance) VALUES (?, ?, 'user', ?)", (u, p, bal))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", f"Account for {u} created!")
                u_entry.delete(0, tk.END)
                p_entry.delete(0, tk.END)
                dep_entry.delete(0, tk.END)
                dep_entry.insert(0, "0")
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Username exists!")
                
        tk.Button(form_frame, text="Create Account", bg=C_RED, fg=C_WHITE, font=("Arial", 11, "bold"), command=create_acc, bd=0).grid(row=3, column=0, columnspan=2, pady=15, ipadx=10, ipady=5)

    def admin_manage_tab(self, parent):
        tk.Label(parent, text="Manage Users", font=("Helvetica", 16, "bold"), bg=C_WHITE, fg=C_DARK).pack(pady=10)
        
        top = tk.Frame(parent, bg=C_WHITE)
        top.pack(fill=tk.X)
        
        tk.Label(top, text="Select User:", bg=C_WHITE).pack(side=tk.LEFT, padx=5)
        # Fetch users
        conn = sqlite3.connect("bank_system.db")
        cur = conn.cursor()
        cur.execute("SELECT username FROM users WHERE role='user'")
        users = [r[0] for r in cur.fetchall()]
        conn.close()
        
        user_var = tk.StringVar()
        combo = ttk.Combobox(top, textvariable=user_var, values=users, state="readonly")
        combo.pack(side=tk.LEFT, padx=5)
        
        edit_frame = tk.Frame(parent, bg=C_LIGHT_GREY, padx=20, pady=20)
        edit_frame.pack(pady=20)
        
        tk.Label(edit_frame, text="New Username", bg=C_LIGHT_GREY).grid(row=0, column=0, pady=5)
        new_u = tk.Entry(edit_frame)
        new_u.grid(row=0, column=1, pady=5)
        
        tk.Label(edit_frame, text="New Password", bg=C_LIGHT_GREY).grid(row=1, column=0, pady=5)
        new_p = tk.Entry(edit_frame)
        new_p.grid(row=1, column=1, pady=5)
        
        def update_user():
            target = user_var.get()
            if not target:
                messagebox.showerror("Error", "Select a user")
                return
            n_usr = new_u.get() or target
            n_pwd = new_p.get()
            
            conn = sqlite3.connect("bank_system.db")
            cur = conn.cursor()
            if n_pwd:
                cur.execute("UPDATE users SET username=?, password=? WHERE username=?", (n_usr, n_pwd, target))
            else:
                cur.execute("UPDATE users SET username=? WHERE username=?", (n_usr, target))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", "User updated successfully!")
            self.admin_manage_tab(parent) # Refresh
            
        tk.Button(edit_frame, text="Update", bg=C_GREY, fg=C_WHITE, command=update_user).grid(row=2, column=0, columnspan=2, pady=10)

    def admin_loans_tab(self, parent):
        tk.Label(parent, text="Pending Loans", font=("Helvetica", 16, "bold"), bg=C_WHITE, fg=C_DARK).pack(pady=10)
        
        tree = ttk.Treeview(parent, columns=("id", "user", "amount", "inst"), show="headings", height=8)
        tree.heading("id", text="ID")
        tree.heading("user", text="Username")
        tree.heading("amount", text="Amount")
        tree.heading("inst", text="Installments")
        tree.pack(fill=tk.X, pady=10)
        
        conn = sqlite3.connect("bank_system.db")
        cur = conn.cursor()
        cur.execute("SELECT id, username, amount, installments_count FROM loans WHERE status='pending'")
        for r in cur.fetchall():
            tree.insert("", "end", values=r)
        conn.close()
        
        act_frame = tk.Frame(parent, bg=C_WHITE)
        act_frame.pack(pady=10)
        
        def action(status):
            selected = tree.selection()
            if not selected:
                messagebox.showerror("Error", "Select a loan request")
                return
            
            item = tree.item(selected[0])['values']
            l_id = item[0]
            l_user = item[1]
            l_amt = float(item[2])
            
            conn = sqlite3.connect("bank_system.db")
            cur = conn.cursor()
            cur.execute("UPDATE loans SET status=? WHERE id=?", (status, l_id))
            if status == "approved":
                cur.execute("UPDATE users SET balance = balance + ? WHERE username = ?", (l_amt, l_user))
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", f"Loan {status}")
            
            for i in tree.get_children():
                tree.delete(i)
            self.admin_loans_tab(parent) # Refresh
            
        tk.Button(act_frame, text="Approve", bg="green", fg="white", font=("Arial", 11, "bold"), command=lambda: action("approved")).pack(side=tk.LEFT, padx=10)
        tk.Button(act_frame, text="Reject", bg=C_RED, fg="white", font=("Arial", 11, "bold"), command=lambda: action("rejected")).pack(side=tk.LEFT, padx=10)

    def show_user_dash(self):
        self.clear()
        self.create_header(f"Dashboard - {self.current_user['username']}")
        
        # User nav
        nav_frame = tk.Frame(self, bg=C_GREY, height=50)
        nav_frame.pack(fill=tk.X)
        
        content = tk.Frame(self, bg=C_WHITE)
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        def show_tab(tab_name):
            for w in content.winfo_children():
                w.destroy()
            if tab_name == "home":
                self.user_home_tab(content)
            elif tab_name == "transfer":
                self.user_transfer_tab(content)
            elif tab_name == "loan":
                self.user_loan_tab(content)
            elif tab_name == "history":
                self.user_history_tab(content)
        
        tk.Button(nav_frame, text="Summery", font=("Arial", 11, "bold"), bg=C_GREY, fg=C_WHITE, bd=0, command=lambda: show_tab("home")).pack(side=tk.LEFT, padx=10, pady=10)
        tk.Button(nav_frame, text="Transfer", font=("Arial", 11, "bold"), bg=C_GREY, fg=C_WHITE, bd=0, command=lambda: show_tab("transfer")).pack(side=tk.LEFT, padx=10, pady=10)
        tk.Button(nav_frame, text="Loans", font=("Arial", 11, "bold"), bg=C_GREY, fg=C_WHITE, bd=0, command=lambda: show_tab("loan")).pack(side=tk.LEFT, padx=10, pady=10)
        tk.Button(nav_frame, text="History", font=("Arial", 11, "bold"), bg=C_GREY, fg=C_WHITE, bd=0, command=lambda: show_tab("history")).pack(side=tk.LEFT, padx=10, pady=10)
        
        show_tab("home")
        
    def user_home_tab(self, parent):
        conn = sqlite3.connect("bank_system.db")
        cur = conn.cursor()
        cur.execute("SELECT balance FROM users WHERE id=?", (self.current_user['id'],))
        bal = cur.fetchone()[0]
        conn.close()
        
        card = tk.Frame(parent, bg=C_RED, padx=30, pady=30, bd=0)
        card.pack(pady=20, fill=tk.X)
        
        tk.Label(card, text="Current Balance", bg=C_RED, fg=C_WHITE, font=("Helvetica", 14)).pack(anchor="w")
        tk.Label(card, text=f"${bal:,.2f}", bg=C_RED, fg=C_WHITE, font=("Helvetica", 36, "bold")).pack(anchor="w", pady=10)

    def user_transfer_tab(self, parent):
        tk.Label(parent, text="Transfer Money", font=("Helvetica", 16, "bold"), bg=C_WHITE, fg=C_DARK).pack(pady=10)
        
        form = tk.Frame(parent, bg=C_LIGHT_GREY, padx=20, pady=20)
        form.pack(pady=10)
        
        tk.Label(form, text="Recipient Username:", bg=C_LIGHT_GREY, font=("Arial", 12)).grid(row=0, column=0, pady=10, sticky="e")
        rec_entry = tk.Entry(form, font=("Arial", 12))
        rec_entry.grid(row=0, column=1, padx=10)
        
        tk.Label(form, text="Amount ($):", bg=C_LIGHT_GREY, font=("Arial", 12)).grid(row=1, column=0, pady=10, sticky="e")
        amt_entry = tk.Entry(form, font=("Arial", 12))
        amt_entry.grid(row=1, column=1, padx=10)
        
        def transfer():
            rec = rec_entry.get()
            try:
                amt = float(amt_entry.get())
                if amt <= 0: return messagebox.showerror("Error", "Invalid amount")
            except:
                return messagebox.showerror("Error", "Invalid amount")
            
            if rec == self.current_user['username']:
                return messagebox.showerror("Error", "Cannot transfer to yourself")
            
            conn = sqlite3.connect("bank_system.db")
            cur = conn.cursor()
            
            # Check balance
            cur.execute("SELECT balance FROM users WHERE id=?", (self.current_user['id'],))
            sender_bal = cur.fetchone()[0]
            if sender_bal < amt:
                conn.close()
                return messagebox.showerror("Error", "Insufficient balance")
                
            # Check receiver
            cur.execute("SELECT id FROM users WHERE username=?", (rec,))
            r_user = cur.fetchone()
            if not r_user:
                conn.close()
                return messagebox.showerror("Error", "Recipient not found in this bank!")
            
            # Execute
            cur.execute("UPDATE users SET balance = balance - ? WHERE id=?", (amt, self.current_user['id']))
            cur.execute("UPDATE users SET balance = balance + ? WHERE username=?", (amt, rec))
            date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            cur.execute("INSERT INTO transactions (sender, receiver, amount, date) VALUES (?, ?, ?, ?)", 
                        (self.current_user['username'], rec, amt, date_str))
            
            conn.commit()
            conn.close()
            messagebox.showinfo("Success", f"Transferred ${amt} to {rec}")
            rec_entry.delete(0, tk.END)
            amt_entry.delete(0, tk.END)

        tk.Button(form, text="Send Money", bg=C_RED, fg=C_WHITE, font=("Arial", 12, "bold"), bd=0, command=transfer).grid(row=2, column=0, columnspan=2, pady=20, ipadx=20, ipady=5)

    def user_loan_tab(self, parent):
        tk.Label(parent, text="Loan Services", font=("Helvetica", 16, "bold"), bg=C_WHITE, fg=C_DARK).pack(pady=10)
        
        conn = sqlite3.connect("bank_system.db")
        cur = conn.cursor()
        cur.execute("SELECT id, amount, status, installments_count, paid_installments, installment_amount FROM loans WHERE username=? AND status IN ('pending', 'approved')", (self.current_user['username'],))
        loan = cur.fetchone()
        conn.close()
        
        if loan:
            l_id, l_amt, status, tot_inst, paid_inst, inst_amt = loan
            f = tk.Frame(parent, bg=C_LIGHT_GREY, padx=20, pady=20)
            f.pack(fill=tk.X, pady=10)
            
            tk.Label(f, text=f"Active Loan Application", font=("Arial", 14, "bold"), bg=C_LIGHT_GREY).pack(anchor="w")
            tk.Label(f, text=f"Amount: ${l_amt:,.2f}", bg=C_LIGHT_GREY).pack(anchor="w")
            tk.Label(f, text=f"Status: {status.upper()}", bg=C_LIGHT_GREY, fg=C_RED if status=="pending" else "green").pack(anchor="w")
            
            if status == "approved":
                rem = tot_inst - paid_inst
                tk.Label(f, text=f"Payment Analysis:", font=("Arial", 12, "bold"), bg=C_LIGHT_GREY).pack(anchor="w", pady=(10,0))
                tk.Label(f, text=f"Total Installments: {tot_inst} | Paid: {paid_inst} | Remaining: {rem}", bg=C_LIGHT_GREY).pack(anchor="w")
                tk.Label(f, text=f"Installment Amount: ${inst_amt:,.2f}", bg=C_LIGHT_GREY).pack(anchor="w")
                
                if rem > 0:
                    def open_pay():
                        self.pay_installment(l_id, inst_amt, l_amt, parent)
                    tk.Button(f, text="Pay Installment", bg=C_GREY, fg=C_WHITE, command=open_pay).pack(pady=10, anchor="w")
                else:
                    tk.Label(f, text="Loan Fully Paid!", fg="green", font=("Arial", 12, "bold"), bg=C_LIGHT_GREY).pack(pady=10, anchor="w")
                    
        else:
            form = tk.Frame(parent, bg=C_LIGHT_GREY, padx=20, pady=20)
            form.pack(pady=10)
            tk.Label(form, text="Apply For a Loan", font=("Arial", 14, "bold"), bg=C_LIGHT_GREY).pack(anchor="w", pady=10)
            
            entry_f = tk.Frame(form, bg=C_LIGHT_GREY)
            entry_f.pack(anchor="w")
            tk.Label(entry_f, text="Amount:", bg=C_LIGHT_GREY).grid(row=0, column=0, pady=5)
            amt_e = tk.Entry(entry_f)
            amt_e.grid(row=0, column=1, pady=5)
            
            tk.Label(entry_f, text="Months (Installments):", bg=C_LIGHT_GREY).grid(row=1, column=0, pady=5)
            months_e = tk.Entry(entry_f)
            months_e.grid(row=1, column=1, pady=5)
            
            def apply_loan():
                try:
                    a = float(amt_e.get())
                    m = int(months_e.get())
                    if a <= 0 or m <= 0: raise ValueError
                except:
                    return messagebox.showerror("Error", "Invalid inputs")
                
                # Interest calculation: 5% flat
                inst_amt = (a * 1.05) / m
                
                conn = sqlite3.connect("bank_system.db")
                cur = conn.cursor()
                cur.execute("INSERT INTO loans (username, amount, status, installments_count, paid_installments, installment_amount) VALUES (?, ?, 'pending', ?, 0, ?)",
                           (self.current_user['username'], a, m, inst_amt))
                conn.commit()
                conn.close()
                messagebox.showinfo("Success", "Loan application submitted!")
                self.user_loan_tab(parent)
                
            tk.Button(form, text="Submit Application", bg=C_RED, fg=C_WHITE, bd=0, command=apply_loan).pack(pady=10)

    def pay_installment(self, l_id, inst_amt, total_loan, parent):
        conn = sqlite3.connect("bank_system.db")
        cur = conn.cursor()
        cur.execute("SELECT balance FROM users WHERE id=?", (self.current_user['id'],))
        bal = cur.fetchone()[0]
        
        if bal < inst_amt:
            messagebox.showerror("Error", "Insufficient balance to pay installment!")
            conn.close()
            return
            
        # Deduct balance
        cur.execute("UPDATE users SET balance = balance - ? WHERE id=?", (inst_amt, self.current_user['id']))
        # Update loan
        cur.execute("UPDATE loans SET paid_installments = paid_installments + 1 WHERE id=?", (l_id,))
        
        # Check if fully paid
        cur.execute("SELECT installments_count, paid_installments FROM loans WHERE id=?", (l_id,))
        inst_c, p_inst = cur.fetchone()
        if inst_c == p_inst:
            cur.execute("UPDATE loans SET status='paid' WHERE id=?", (l_id,))
            messagebox.showinfo("Congratulations", "Loan fully paid!")
        else:
            messagebox.showinfo("Success", "Installment paid successfully!")
            
        # Record transaction
        date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cur.execute("INSERT INTO transactions (sender, receiver, amount, date) VALUES (?, ?, ?, ?)", 
                    (self.current_user['username'], 'BANK_LOAN_PAYMENT', inst_amt, date_str))
        
        conn.commit()
        conn.close()
        
        for w in parent.winfo_children(): w.destroy()
        self.user_loan_tab(parent)

    def user_history_tab(self, parent):
        tk.Label(parent, text="Transaction Records", font=("Helvetica", 16, "bold"), bg=C_WHITE, fg=C_DARK).pack(pady=10)
        
        tree = ttk.Treeview(parent, columns=("date", "type", "other_party", "amount"), show="headings", height=15)
        tree.heading("date", text="Date")
        tree.heading("type", text="Sent/Received")
        tree.heading("other_party", text="Details")
        tree.heading("amount", text="Amount")
        tree.pack(fill=tk.BOTH, expand=True, pady=10)
        
        conn = sqlite3.connect("bank_system.db")
        cur = conn.cursor()
        cur.execute("SELECT sender, receiver, amount, date FROM transactions WHERE sender=? OR receiver=? ORDER BY id DESC", 
                    (self.current_user['username'], self.current_user['username']))
        
        for r in cur.fetchall():
            sender, rec, amt, date = r
            if sender == self.current_user['username']:
                t_type = "Sent"
                other = f"To: {rec}"
                amt_str = f"- ${amt:,.2f}"
            else:
                t_type = "Received"
                other = f"From: {sender}"
                amt_str = f"+ ${amt:,.2f}"
            
            tree.insert("", "end", values=(date, t_type, other, amt_str))
            
        conn.close()

if __name__ == "__main__":
    app = BankApp()
    app.mainloop()
