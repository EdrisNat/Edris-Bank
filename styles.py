import tkinter as tk
from tkinter import ttk

class Styles:
    def __init__(self):
        self.setup_styles()
    
    def setup_styles(self):
        style = ttk.Style()
        
        # Configure the theme first
        style.theme_use('clam')  # 'clam' theme has better button styling
        
        # Label styles
        style.configure('Title.TLabel', 
                       font=('Arial', 16, 'bold'),
                       foreground='#2c3e50')
        style.configure('Subtitle.TLabel',
                       font=('Arial', 12),
                       foreground='#34495e')
        style.configure('Success.TLabel',
                       font=('Arial', 10),
                       foreground='#27ae60')
        style.configure('Error.TLabel',
                       font=('Arial', 10),
                       foreground='#e74c3c')
        
        # Button styles - Fixed configuration
        style.configure('Primary.TButton',
                       font=('Arial', 10, 'bold'),
                       background='#3498db',
                       foreground='white',
                       focuscolor='none')
        
        style.configure('Accent.TButton',
                       font=('Arial', 10, 'bold'),
                       background='#2ecc71',
                       foreground='white',
                       focuscolor='none')
        
        style.configure('Success.TButton',
                       font=('Arial', 10, 'bold'),
                       background='#27ae60',
                       foreground='white',
                       focuscolor='none')
        
        style.configure('Warning.TButton',
                       font=('Arial', 10, 'bold'),
                       background='#f39c12',
                       foreground='white',
                       focuscolor='none')
        
        # Map button states for better visual feedback
        style.map('Primary.TButton',
                 background=[('active', '#2980b9'), ('pressed', '#1c5a7d')])
        
        style.map('Accent.TButton',
                 background=[('active', '#27ae60'), ('pressed', '#1e8449')])
        
        style.map('Success.TButton',
                 background=[('active', '#229954'), ('pressed', '#186340')])
        
        style.map('Warning.TButton',
                 background=[('active', '#e67e22'), ('pressed', '#bf6516')])
    
    @staticmethod
    def get_colors():
        return {
            'primary': '#3498db',
            'success': '#2ecc71',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'dark': '#2c3e50',
            'light': '#ecf0f1'
        }