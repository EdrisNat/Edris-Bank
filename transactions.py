import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from database import Database
from statements import StatementGenerator

class TransactionSystem:
    def __init__(self, root, user_data, on_logout):
        self.root = root
        self.user_data = user_data
        self.db = Database()
        self.statement_gen = StatementGenerator()
        self.on_logout = on_logout
        self.setup_transaction_ui()
        # Display balance and mini-statement immediately after login
        self.update_balance_display()
        self.show_mini_statement()
    
    def format_ugx(self, amount):
        """Format amount as UGX without decimal places"""
        return f"UGX {int(amount):,}"
    
    def update_balance_display(self):
        success, balance = self.db.get_balance(self.user_data['account_number'])
        if success:
            # Update both the display and user_data
            self.user_data['balance'] = balance
            formatted_balance = self.format_ugx(balance)
            self.balance_label.config(text=formatted_balance)
        else:
            self.balance_label.config(text="Error loading balance")
            messagebox.showerror("Error", "Could not retrieve balance")
    
    def show_mini_statement(self):
        """Display recent transactions in the mini-statement area"""
        print("Loading mini-statement...")
        mini_statement = self.statement_gen.get_mini_statement(self.user_data['account_number'])
        
        self.mini_statement_text.config(state=tk.NORMAL)
        self.mini_statement_text.delete(1.0, tk.END)
        
        if mini_statement.empty:
            self.mini_statement_text.insert(tk.END, "No transactions yet.")
            print("No transactions to display in mini-statement")
        else:
            statement_text = self.statement_gen.format_statement_for_display(mini_statement)
            self.mini_statement_text.insert(tk.END, statement_text)
            print(f"Displayed {len(mini_statement)} transactions in mini-statement")
        
        self.mini_statement_text.config(state=tk.DISABLED)
    
    def view_full_statement(self):
        """Open a new window with full transaction statement"""
        print("Opening full statement view...")
        success, transactions = self.statement_gen.generate_statement(self.user_data['account_number'])
        
        statement_window = tk.Toplevel(self.root)
        statement_window.title("Edris Bank - Full Statement")
        statement_window.geometry("900x700")
        statement_window.configure(bg='#f5f6fa')
        
        # Header
        header_frame = ttk.Frame(statement_window)
        header_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Label(header_frame, 
                 text=f"Statement for Account: {self.user_data['account_number']}",
                 font=('Arial', 16, 'bold'), foreground='#2c3e50').pack(side='left')
        
        # Export button
        export_btn = tk.Button(header_frame, text='Export to File', 
                  command=self.export_statement,
                  bg='#27ae60',
                  fg='white',
                  font=('Arial', 10, 'bold'),
                  padx=15,
                  pady=5)
        export_btn.pack(side='right')
        
        # Statement text area
        statement_text = scrolledtext.ScrolledText(
            statement_window, 
            font=('Courier New', 9),
            wrap=tk.WORD
        )
        statement_text.pack(fill='both', expand=True, padx=20, pady=10)
        
        if success:
            if not transactions.empty:
                full_statement = self.statement_gen.format_statement_for_display(transactions)
                statement_text.insert(tk.END, full_statement)
                print(f"Displayed full statement with {len(transactions)} transactions")
            else:
                statement_text.insert(tk.END, "No transactions found for this account.")
                print("No transactions found for full statement")
        else:
            statement_text.insert(tk.END, f"Error loading statement: {transactions}")
            print(f"Error loading statement: {transactions}")
        
        statement_text.config(state=tk.DISABLED)
    
    def export_statement(self):
        """Export statement to text file"""
        success, message = self.statement_gen.export_statement_to_text(self.user_data['account_number'])
        if success:
            messagebox.showinfo("Success", message)
        else:
            messagebox.showerror("Error", message)
    
    def log_transaction(self, transaction_type, amount, description="", reference=""):
        """Helper method to log transactions"""
        self.statement_gen.log_transaction(
            self.user_data['account_number'],
            transaction_type,
            amount,
            self.user_data['balance'],
            description,
            reference
        )
    
    def setup_transaction_ui(self):
        # Clear existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Create main frame with scrollbar
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True)
        
        # Create a canvas for scrolling
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Header
        header_frame = ttk.Frame(scrollable_frame)
        header_frame.pack(fill='x', padx=20, pady=10)
        
        welcome_text = f"Welcome, {self.user_data['first_name']} {self.user_data['last_name']}!"
        ttk.Label(header_frame, text=welcome_text, 
                 font=('Arial', 16, 'bold'), foreground='#2c3e50').pack(side='left')
        
        # Statement button
        statement_btn = tk.Button(header_frame, text='View Statement', 
                  command=self.view_full_statement,
                  bg='#34495e',
                  fg='white',
                  font=('Arial', 10, 'bold'),
                  padx=15,
                  pady=5,
                  relief='flat')
        statement_btn.pack(side='left', padx=10)
        
        # Add hover effects for statement button
        def on_enter_stmt(e):
            statement_btn['bg'] = '#2c3e50'
        def on_leave_stmt(e):
            statement_btn['bg'] = '#34495e'
        statement_btn.bind("<Enter>", on_enter_stmt)
        statement_btn.bind("<Leave>", on_leave_stmt)
        
        logout_btn = tk.Button(header_frame, text='Logout', 
                  command=self.on_logout,
                  bg='#e74c3c',
                  fg='white',
                  font=('Arial', 10, 'bold'),
                  padx=15,
                  pady=5,
                  relief='flat')
        logout_btn.pack(side='right')
        
        # Add hover effects for logout button
        def on_enter_logout(e):
            logout_btn['bg'] = '#c0392b'
        def on_leave_logout(e):
            logout_btn['bg'] = '#e74c3c'
        logout_btn.bind("<Enter>", on_enter_logout)
        logout_btn.bind("<Leave>", on_leave_logout)
        
        # Balance Display Frame
        self.balance_frame = ttk.LabelFrame(scrollable_frame, text='Account Balance', padding=20)
        self.balance_frame.pack(fill='x', padx=20, pady=15)
        
        # Account number display
        acc_label = ttk.Label(self.balance_frame, 
                             text=f"Account: {self.user_data['account_number']}",
                             font=('Arial', 10))
        acc_label.pack()
        
        # Balance amount (larger font)
        self.balance_label = ttk.Label(self.balance_frame, 
                                      text='Loading...',
                                      font=('Arial', 24, 'bold'),
                                      foreground='#2ecc71')
        self.balance_label.pack(pady=10)
        
        # Mini Statement Frame
        self.statement_frame = ttk.LabelFrame(scrollable_frame, text='Recent Transactions', padding=15)
        self.statement_frame.pack(fill='x', padx=20, pady=10)
        
        self.mini_statement_text = scrolledtext.ScrolledText(
            self.statement_frame, 
            height=4,
            font=('Courier New', 9),
            wrap=tk.WORD
        )
        self.mini_statement_text.pack(fill='both', expand=True)
        self.mini_statement_text.config(state=tk.DISABLED)
        
        # Transactions Frame
        trans_frame = ttk.LabelFrame(scrollable_frame, text='Banking Operations', padding=20)
        trans_frame.pack(fill='x', padx=20, pady=10)
        
        # Deposit Section
        deposit_frame = ttk.Frame(trans_frame)
        deposit_frame.pack(fill='x', pady=10)
        
        ttk.Label(deposit_frame, text='Deposit Amount (UGX):', 
                 font=('Arial', 10)).pack(side='left')
        
        self.deposit_entry = ttk.Entry(deposit_frame, width=15, font=('Arial', 10))
        self.deposit_entry.pack(side='left', padx=10)
        
        deposit_btn = tk.Button(deposit_frame, text='Deposit', 
                  command=self.deposit,
                  bg='#3498db',
                  fg='white',
                  font=('Arial', 10, 'bold'),
                  padx=15,
                  pady=5,
                  relief='flat')
        deposit_btn.pack(side='left', padx=5)
        
        # Add hover effects for deposit button
        def on_enter_deposit(e):
            deposit_btn['bg'] = '#2980b9'
        def on_leave_deposit(e):
            deposit_btn['bg'] = '#3498db'
        deposit_btn.bind("<Enter>", on_enter_deposit)
        deposit_btn.bind("<Leave>", on_leave_deposit)
        
        # Withdraw Section
        withdraw_frame = ttk.Frame(trans_frame)
        withdraw_frame.pack(fill='x', pady=10)
        
        ttk.Label(withdraw_frame, text='Withdraw Amount (UGX):', 
                 font=('Arial', 10)).pack(side='left')
        
        self.withdraw_entry = ttk.Entry(withdraw_frame, width=15, font=('Arial', 10))
        self.withdraw_entry.pack(side='left', padx=10)
        
        withdraw_btn = tk.Button(withdraw_frame, text='Withdraw', 
                  command=self.withdraw,
                  bg='#f39c12',
                  fg='white',
                  font=('Arial', 10, 'bold'),
                  padx=15,
                  pady=5,
                  relief='flat')
        withdraw_btn.pack(side='left', padx=5)
        
        # Add hover effects for withdraw button
        def on_enter_withdraw(e):
            withdraw_btn['bg'] = '#e67e22'
        def on_leave_withdraw(e):
            withdraw_btn['bg'] = '#f39c12'
        withdraw_btn.bind("<Enter>", on_enter_withdraw)
        withdraw_btn.bind("<Leave>", on_leave_withdraw)
        
        # Mobile Money Section
        momo_frame = ttk.Frame(trans_frame)
        momo_frame.pack(fill='x', pady=10)
        
        ttk.Label(momo_frame, text='Send Mobile Money:', 
                 font=('Arial', 10, 'bold')).pack(anchor='w', pady=5)
        
        momo_subframe = ttk.Frame(momo_frame)
        momo_subframe.pack(fill='x')
        
        ttk.Label(momo_subframe, text='Phone:').pack(side='left')
        self.momo_phone_entry = ttk.Entry(momo_subframe, width=15, font=('Arial', 10))
        self.momo_phone_entry.pack(side='left', padx=5)
        
        ttk.Label(momo_subframe, text='Amount (UGX):').pack(side='left', padx=(20, 0))
        self.momo_amount_entry = ttk.Entry(momo_subframe, width=15, font=('Arial', 10))
        self.momo_amount_entry.pack(side='left', padx=5)
        
        momo_btn = tk.Button(momo_subframe, text='Send Money', 
                  command=self.send_mobile_money,
                  bg='#9b59b6',
                  fg='white',
                  font=('Arial', 10, 'bold'),
                  padx=15,
                  pady=5,
                  relief='flat')
        momo_btn.pack(side='left', padx=10)
        
        # Add hover effects for mobile money button
        def on_enter_momo(e):
            momo_btn['bg'] = '#8e44ad'
        def on_leave_momo(e):
            momo_btn['bg'] = '#9b59b6'
        momo_btn.bind("<Enter>", on_enter_momo)
        momo_btn.bind("<Leave>", on_leave_momo)
        
        # Add mousewheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Update scrollregion after everything is packed
        self.root.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))
    
    def deposit(self):
        try:
            amount = float(self.deposit_entry.get())
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be positive")
                return
            
            # Convert to whole number (UGX doesn't have decimals)
            amount = int(amount)
            
            new_balance = self.user_data['balance'] + amount
            success, message = self.db.update_balance(self.user_data['account_number'], new_balance)
            
            if success:
                # Log the transaction
                self.log_transaction("DEPOSIT", amount, "Cash deposit")
                
                messagebox.showinfo("Success", f"Deposited {self.format_ugx(amount)} successfully!")
                self.deposit_entry.delete(0, tk.END)
                self.update_balance_display()
                self.show_mini_statement()  # Refresh mini-statement
            else:
                messagebox.showerror("Error", message)
        
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
    
    def withdraw(self):
        try:
            amount = float(self.withdraw_entry.get())
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be positive")
                return
            
            # Convert to whole number (UGX doesn't have decimals)
            amount = int(amount)
            
            if amount > self.user_data['balance']:
                messagebox.showerror("Error", "Insufficient funds")
                return
            
            new_balance = self.user_data['balance'] - amount
            success, message = self.db.update_balance(self.user_data['account_number'], new_balance)
            
            if success:
                # Log the transaction
                self.log_transaction("WITHDRAWAL", amount, "Cash withdrawal")
                
                messagebox.showinfo("Success", f"Withdrew {self.format_ugx(amount)} successfully!")
                self.withdraw_entry.delete(0, tk.END)
                self.update_balance_display()
                self.show_mini_statement()  # Refresh mini-statement
            else:
                messagebox.showerror("Error", message)
        
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")
    
    def send_mobile_money(self):
        try:
            phone = self.momo_phone_entry.get().strip()
            amount = float(self.momo_amount_entry.get())
            
            if not phone:
                messagebox.showerror("Error", "Please enter phone number")
                return
            
            if amount <= 0:
                messagebox.showerror("Error", "Amount must be positive")
                return
            
            # Convert to whole number (UGX doesn't have decimals)
            amount = int(amount)
            
            if amount > self.user_data['balance']:
                messagebox.showerror("Error", "Insufficient funds")
                return
            
            new_balance = self.user_data['balance'] - amount
            success, message = self.db.update_balance(self.user_data['account_number'], new_balance)
            
            if success:
                # Log the transaction
                self.log_transaction("MOBILE_MONEY", amount, f"Mobile money to {phone}")
                
                messagebox.showinfo("Success", 
                                  f"Sent {self.format_ugx(amount)} to {phone} successfully!")
                self.momo_phone_entry.delete(0, tk.END)
                self.momo_amount_entry.delete(0, tk.END)
                self.update_balance_display()
                self.show_mini_statement()  # Refresh mini-statement
            else:
                messagebox.showerror("Error", message)
        
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid amount")