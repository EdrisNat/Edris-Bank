import tkinter as tk
from tkinter import ttk, messagebox
from database import Database

class AuthSystem:
    def __init__(self, root, on_login_success):
        self.root = root
        self.db = Database()
        self.on_login_success = on_login_success
        self.setup_auth_ui()
    
    def setup_auth_ui(self):
        # Clear existing widgets
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Login Frame
        self.login_frame = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(self.login_frame, text='Login')
        
        # Register Frame
        self.register_frame = ttk.Frame(self.notebook, padding=20)
        self.notebook.add(self.register_frame, text='Register')
        
        self.setup_login_tab()
        self.setup_register_tab()
    
    def setup_login_tab(self):
        ttk.Label(self.login_frame, text='Edris Bank - Login', 
                 style='Title.TLabel').grid(row=0, column=0, columnspan=2, pady=10)
        
        ttk.Label(self.login_frame, text='Account Number:').grid(row=1, column=0, sticky='w', pady=5)
        self.login_acc_entry = ttk.Entry(self.login_frame, width=25)
        self.login_acc_entry.grid(row=1, column=1, pady=5, padx=10)
        
        ttk.Label(self.login_frame, text='PIN:').grid(row=2, column=0, sticky='w', pady=5)
        self.login_pin_entry = ttk.Entry(self.login_frame, width=25, show='*')
        self.login_pin_entry.grid(row=2, column=1, pady=5, padx=10)
        
        login_btn = ttk.Button(self.login_frame, text='Login', 
                              command=self.login, style='Primary.TButton')
        login_btn.grid(row=3, column=0, columnspan=2, pady=15)
        
        # Bind Enter key to login
        self.login_pin_entry.bind('<Return>', lambda e: self.login())
    
    def setup_register_tab(self):
        ttk.Label(self.register_frame, text='Edris Bank - Register', 
                 style='Title.TLabel').grid(row=0, column=0, columnspan=2, pady=10)
        
        fields = [
            ('Account Number:', 'acc_entry'),
            ('First Name:', 'first_name_entry'),
            ('Last Name:', 'last_name_entry'),
            ('Sex (M/F):', 'sex_entry'),
            ('Address:', 'address_entry'),
            ('Contact:', 'contact_entry'),
            ('PIN (4 digits):', 'pin_entry')
        ]
        
        self.entries = {}
        for i, (label, key) in enumerate(fields, 1):
            ttk.Label(self.register_frame, text=label).grid(row=i, column=0, sticky='w', pady=5)
            entry = ttk.Entry(self.register_frame, width=25)
            entry.grid(row=i, column=1, pady=5, padx=10)
            self.entries[key] = entry
        
        # Make PIN field show asterisks
        self.entries['pin_entry'].config(show='*')
        
        register_btn = ttk.Button(self.register_frame, text='Register', 
                                 command=self.register, style='Primary.TButton')
        register_btn.grid(row=len(fields)+1, column=0, columnspan=2, pady=15)
    
    def login(self):
        account_number = self.login_acc_entry.get().strip()
        pin = self.login_pin_entry.get().strip()
        
        if not account_number or not pin:
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        print(f"Attempting login with Account: '{account_number}', PIN: '{pin}'")
        
        success, result = self.db.verify_login(account_number, pin)
        
        if success:
            print("Login successful!")
            self.on_login_success(result)
        else:
            print(f"Login failed: {result}")
            messagebox.showerror("Login Failed", result)
    
    def register(self):
        # Get all field values
        account_data = {
            'account_number': self.entries['acc_entry'].get().strip(),
            'first_name': self.entries['first_name_entry'].get().strip(),
            'last_name': self.entries['last_name_entry'].get().strip(),
            'sex': self.entries['sex_entry'].get().strip().upper(),
            'address': self.entries['address_entry'].get().strip(),
            'contact': self.entries['contact_entry'].get().strip(),
            'pin': self.entries['pin_entry'].get().strip(),
            'balance': 0  # Initial balance
        }
        
        # Validation
        for field, value in account_data.items():
            if not value and field != 'balance':
                messagebox.showerror("Error", f"Please fill in all fields")
                return
        
        if len(account_data['pin']) != 4 or not account_data['pin'].isdigit():
            messagebox.showerror("Error", "PIN must be 4 digits")
            return
        
        if account_data['sex'] not in ['M', 'F']:
            messagebox.showerror("Error", "Sex must be 'M' or 'F'")
            return
        
        # Create account
        success, message = self.db.create_account(account_data)
        
        if success:
            messagebox.showinfo("Success", message)
            self.clear_register_fields()
            self.notebook.select(0)  # Switch to login tab
        else:
            messagebox.showerror("Registration Failed", message)
    
    def clear_register_fields(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)