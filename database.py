import pandas as pd
import os
from pathlib import Path

class Database:
    def __init__(self):
        self.filename = "edris_bank_data.xlsx"
        self.ensure_file_exists()
    
    def ensure_file_exists(self):
        if not os.path.exists(self.filename):
            df = pd.DataFrame(columns=[
                'account_number', 'first_name', 'last_name', 'sex', 
                'address', 'contact', 'pin', 'balance'
            ])
            # Set specific data types
            df['account_number'] = df['account_number'].astype(str)
            df['pin'] = df['pin'].astype(str)
            df.to_excel(self.filename, index=False)
    
    def create_account(self, account_data):
        try:
            # Read existing data
            df = pd.read_excel(self.filename, dtype={'account_number': str, 'pin': str})
            
            # Convert account number to string for comparison
            account_num_str = str(account_data['account_number']).strip()
            
            # Check if account already exists
            if account_num_str in df['account_number'].values:
                return False, "Account number already exists"
            
            # Ensure PIN is stored as string with leading zeros preserved
            account_data['pin'] = str(account_data['pin']).strip().zfill(4)
            account_data['account_number'] = account_num_str
            # Ensure balance is stored as integer (whole number)
            account_data['balance'] = int(account_data['balance'])
            
            new_account = pd.DataFrame([account_data])
            df = pd.concat([df, new_account], ignore_index=True)
            
            # Ensure data types are preserved
            df['account_number'] = df['account_number'].astype(str)
            df['pin'] = df['pin'].astype(str)
            df['balance'] = df['balance'].astype(int)  # Store as integer
            
            df.to_excel(self.filename, index=False)
            
            # Log the initial account creation transaction
            try:
                from statements import StatementGenerator
                stmt = StatementGenerator()
                stmt.log_transaction(
                    account_data['account_number'],
                    "ACCOUNT_OPENING",
                    0,  # No amount for account opening
                    account_data['balance'],  # Initial balance (usually 0)
                    f"Account opened for {account_data['first_name']} {account_data['last_name']}"
                )
                print(f"Account creation transaction logged for {account_data['account_number']}")
            except Exception as log_error:
                print(f"Warning: Could not log account creation transaction: {log_error}")
                # Don't fail the account creation if logging fails
            
            return True, "Account created successfully"

        except Exception as e:
            return False, f"Error creating account: {str(e)}"
    def verify_login(self, account_number, pin):
        try:
            # Read with explicit data types to preserve leading zeros
            df = pd.read_excel(self.filename, dtype={'account_number': str, 'pin': str})
            
            # Convert both to strings for comparison
            account_number_str = str(account_number).strip()
            pin_str = str(pin).strip().zfill(4)  # Ensure 4 digits with leading zeros
            
            # Find account with string comparison
            account = df[df['account_number'] == account_number_str]
            
            if not account.empty:
                stored_pin = str(account.iloc[0]['pin']).strip()
                
                if stored_pin == pin_str:
                    user_data = account.iloc[0].to_dict()
                    # Convert balance to integer (whole number)
                    user_data['balance'] = int(user_data['balance'])
                    return True, user_data
                
            return False, "Invalid account number or PIN"
        
        except Exception as e:
            print(f"Login error: {e}")
            return False, f"Error verifying login: {str(e)}"
    
    def update_balance(self, account_number, new_balance):
        try:
            df = pd.read_excel(self.filename, dtype={'account_number': str, 'pin': str})
            account_number_str = str(account_number).strip()
            mask = df['account_number'] == account_number_str
            if mask.any():
                # Store as integer (whole number)
                df.loc[mask, 'balance'] = int(new_balance)
                df.to_excel(self.filename, index=False)
                return True, "Balance updated successfully"
            return False, "Account not found"
        
        except Exception as e:
            return False, f"Error updating balance: {str(e)}"
    
    def get_balance(self, account_number):
        try:
            df = pd.read_excel(self.filename, dtype={'account_number': str, 'pin': str})
            account_number_str = str(account_number).strip()
            account = df[df['account_number'] == account_number_str]
            if not account.empty:
                return True, int(account.iloc[0]['balance'])  # Return as integer
            return False, "Account not found"
        
        except Exception as e:
            return False, f"Error getting balance: {str(e)}"
    
    def account_exists(self, account_number):
        try:
            df = pd.read_excel(self.filename, dtype={'account_number': str, 'pin': str})
            account_number_str = str(account_number).strip()
            return account_number_str in df['account_number'].values
        except Exception as e:
            print(f"Account exists check error: {e}")
            return False