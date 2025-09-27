import pandas as pd
import os
from datetime import datetime

class StatementGenerator:
    def __init__(self):
        self.transactions_file = "edris_bank_transactions.xlsx"
        self.ensure_transactions_file_exists()
    
    def ensure_transactions_file_exists(self):
        """Create transactions file with proper structure if it doesn't exist"""
        try:
            if not os.path.exists(self.transactions_file):
                print(f"Creating new transactions file: {self.transactions_file}")
                df = pd.DataFrame(columns=[
                    'timestamp', 'account_number', 'transaction_type', 
                    'amount', 'balance_after', 'description', 'reference'
                ])
                df.to_excel(self.transactions_file, index=False)
                print("Transactions file created successfully")
            else:
                print(f"Transactions file already exists: {self.transactions_file}")
        except Exception as e:
            print(f"Error creating transactions file: {e}")
    
    def log_transaction(self, account_number, transaction_type, amount, balance_after, description="", reference=""):
        """Log a transaction to the Excel file"""
        try:
            print(f"Attempting to log transaction: {transaction_type} for account {account_number}")
            
            # Read existing data
            df = pd.read_excel(self.transactions_file)
            print(f"Current transactions file shape: {df.shape}")
            
            # Create new transaction
            new_transaction = {
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'account_number': str(account_number),
                'transaction_type': transaction_type,
                'amount': int(amount),
                'balance_after': int(balance_after),
                'description': description,
                'reference': reference
            }
            
            print(f"New transaction data: {new_transaction}")
            
            # Add new transaction to DataFrame
            new_df = pd.DataFrame([new_transaction])
            df = pd.concat([df, new_df], ignore_index=True)
            
            # Save back to Excel
            df.to_excel(self.transactions_file, index=False)
            print(f"Transaction logged successfully for account {account_number}")
            return True
            
        except Exception as e:
            print(f"Error logging transaction: {e}")
            return False
    
    def generate_statement(self, account_number, start_date=None, end_date=None):
        """Generate statement for a specific account"""
        try:
            print(f"Generating statement for account: {account_number}")
            
            # Read transactions data
            df = pd.read_excel(self.transactions_file)
            print(f"Total transactions in file: {len(df)}")
            
            if df.empty:
                print("Transactions file is empty")
                return True, df
            
            # Convert account_number to string for comparison
            account_number_str = str(account_number)
            print(f"Looking for transactions for account: {account_number_str}")
            print(f"All account numbers in file: {df['account_number'].unique()}")
            
            # Filter by account number - FIXED: Use string comparison
            account_transactions = df[df['account_number'].astype(str) == account_number_str]
            print(f"Found {len(account_transactions)} transactions for account {account_number_str}")
            
            if not account_transactions.empty:
                # Convert timestamp to datetime for filtering
                account_transactions = account_transactions.copy()
                account_transactions['timestamp'] = pd.to_datetime(account_transactions['timestamp'])
                
                # Filter by date range if provided
                if start_date:
                    start_date = pd.to_datetime(start_date)
                    account_transactions = account_transactions[account_transactions['timestamp'] >= start_date]
                
                if end_date:
                    end_date = pd.to_datetime(end_date)
                    account_transactions = account_transactions[account_transactions['timestamp'] <= end_date]
                
                # Sort by timestamp (newest first)
                account_transactions = account_transactions.sort_values('timestamp', ascending=False)
                # Convert timestamp back to string for display
                account_transactions = account_transactions.copy()
                account_transactions['timestamp'] = account_transactions['timestamp'].dt.strftime("%Y-%m-%d %H:%M:%S")
            
            return True, account_transactions
            
        except Exception as e:
            print(f"Error generating statement: {e}")
            return False, f"Error generating statement: {str(e)}"
    
    def get_mini_statement(self, account_number, limit=5):
        """Get recent transactions for dashboard display"""
        try:
            print(f"Getting mini-statement for account: {account_number}")
            success, transactions = self.generate_statement(account_number)
            
            if success and not transactions.empty:
                print(f"Returning {min(limit, len(transactions))} transactions for mini-statement")
                return transactions.head(limit)
            else:
                print("No transactions found for mini-statement")
                return pd.DataFrame()
                
        except Exception as e:
            print(f"Error getting mini-statement: {e}")
            return pd.DataFrame()
    
    def format_statement_for_display(self, transactions_df):
        """Format transactions for nice display"""
        try:
            if transactions_df.empty:
                return "No transactions found"
            
            statement_lines = []
            statement_lines.append("EDRIS BANK - FINANCIAL STATEMENT")
            statement_lines.append("=" * 60)
            statement_lines.append(f"{'Date/Time':19} | {'Type':12} | {'Amount':15} | {'Balance':15} | Description")
            statement_lines.append("-" * 60)
            
            for _, transaction in transactions_df.iterrows():
                timestamp = transaction['timestamp']
                trans_type = transaction['transaction_type']
                amount = transaction['amount']
                balance_after = transaction['balance_after']
                description = transaction.get('description', '')
                
                # Format amount with sign
                if trans_type in ['DEPOSIT', 'INTEREST', 'ACCOUNT_OPENING']:
                    amount_str = f"+UGX {amount:,}"
                elif trans_type in ['WITHDRAWAL', 'MOBILE_MONEY', 'FEE']:
                    amount_str = f"-UGX {amount:,}"
                else:
                    amount_str = f"UGX {amount:,}"
                
                # Truncate timestamp if needed
                display_time = timestamp[:19] if len(timestamp) > 19 else timestamp
                
                line = f"{display_time:19} | {trans_type:12} | {amount_str:15} | UGX {balance_after:>9,} | {description}"
                statement_lines.append(line)
            
            statement_lines.append("=" * 60)
            return "\n".join(statement_lines)
            
        except Exception as e:
            return f"Error formatting statement: {str(e)}"

    def export_statement_to_text(self, account_number, filename=None):
        """Export statement to a text file"""
        try:
            success, transactions = self.generate_statement(account_number)
            
            if not success or transactions.empty:
                return False, "No transactions to export"
            
            if not filename:
                filename = f"edris_bank_statement_{account_number}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            statement_text = self.format_statement_for_display(transactions)
            
            with open(filename, 'w') as f:
                f.write(statement_text)
            
            return True, f"Statement exported to {filename}"
            
        except Exception as e:
            return False, f"Error exporting statement: {str(e)}"