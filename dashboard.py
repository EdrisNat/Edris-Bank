import tkinter as tk
from auth import AuthSystem
from transactions import TransactionSystem

class Dashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Edris Bank System")
        self.root.geometry("700x500")
        self.root.configure(bg='#f5f6fa')
        
        self.current_user = None
        self.show_auth()
    
    def show_auth(self):
        self.auth_system = AuthSystem(self.root, self.on_login_success)
    
    def show_dashboard(self):
        self.transaction_system = TransactionSystem(
            self.root, self.current_user, self.on_logout
        )
    
    def on_login_success(self, user_data):
        self.current_user = user_data
        self.show_dashboard()
    
    def on_logout(self):
        self.current_user = None
        self.show_auth()