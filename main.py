import tkinter as tk
from dashboard import Dashboard
from styles import Styles

def main():
    root = tk.Tk()
    
    # Setup styles
    styles = Styles()
    
    # Create and run the application
    app = Dashboard(root)
    root.mainloop()

if __name__ == "__main__":
    main()