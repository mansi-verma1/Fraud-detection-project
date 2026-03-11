import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog
import csv
from fraud_detection_logic import FraudDetector

class FraudApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Fraud Detection System")
        self.root.geometry("800x600")
        self.root.configure(bg="#f0f0f0")

        # Style configuration
        style = ttk.Style()
        style.configure("TFrame", background="#f0f0f0")
        style.configure("TButton", padding=6, relief="flat", background="#007bff", foreground="white", font=('Helvetica', 10, 'bold'))
        style.configure("TLabel", background="#f0f0f0", font=('Helvetica', 11))
        style.configure("Header.TLabel", font=('Helvetica', 16, 'bold'))

        # Main frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Header
        header_label = ttk.Label(main_frame, text="Transaction Analysis", style="Header.TLabel")
        header_label.pack(pady=(0, 20))
        
        # File selection button
        self.load_button = ttk.Button(main_frame, text="Load Transactions CSV", command=self.load_csv)
        self.load_button.pack(pady=10)

        # File path label
        self.file_path_label = ttk.Label(main_frame, text="No file loaded.")
        self.file_path_label.pack(pady=(0, 10))

        # Results display area
        results_frame = ttk.Frame(main_frame)
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        results_label = ttk.Label(results_frame, text="Analysis Results:")
        results_label.pack(anchor='w')

        self.results_text = scrolledtext.ScrolledText(results_frame, wrap=tk.WORD, height=15, font=('Courier New', 10))
        self.results_text.pack(fill=tk.BOTH, expand=True)
        self.results_text.config(state=tk.DISABLED) # Make it read-only initially

        self.transactions = []

    def load_csv(self):
        """Opens a file dialog to select a CSV file and loads the data."""
        file_path = filedialog.askopenfilename(
            title="Select a CSV file",
            filetypes=(("CSV files", "*.csv"), ("All files", "*.*"))
        )
        if not file_path:
            return

        self.transactions = []
        try:
            with open(file_path, 'r', newline='', encoding='utf-8') as csvfile:
                # First, check if the file is empty by trying to read the first line.
                first_line = csvfile.readline()
                if not first_line:
                    self.file_path_label.config(text=f"Error: {file_path.split('/')[-1]} is empty.")
                    self.update_results(f"The file '{file_path.split('/')[-1]}' is completely empty.\nPlease add transaction data to it.\n", clear=True)
                    return

                # Check for expected headers.
                expected_headers = ['user_id', 'amount', 'timestamp']
                actual_headers = [h.strip() for h in first_line.strip().split(',')]
                
                if actual_headers != expected_headers:
                    self.file_path_label.config(text=f"Error: Invalid headers in {file_path.split('/')[-1]}")
                    self.update_results(
                        f"The file '{file_path.split('/')[-1]}' has incorrect or missing headers.\n\n"
                        f"Expected headers: {', '.join(expected_headers)}\n"
                        f"Found headers:    {', '.join(actual_headers)}\n\n"
                        f"Please make sure the first line of the file is exactly: user_id,amount,timestamp\n", 
                        clear=True)
                    return

                # Reset file pointer to the beginning to include the header for DictReader.
                csvfile.seek(0)
                reader = csv.DictReader(csvfile)
                self.transactions = list(reader)

            # This case now specifically means there's a header but no data rows.
            if not self.transactions:
                self.file_path_label.config(text=f"Warning: No data in {file_path.split('/')[-1]}")
                self.update_results(f"Loaded file '{file_path.split('/')[-1]}', but it contains no transaction data rows below the header.\n", clear=True)
                return

            self.file_path_label.config(text=f"Loaded {len(self.transactions)} transactions from {file_path.split('/')[-1]}")
            self.process_transactions()
        except Exception as e:
            self.file_path_label.config(text="Error loading file.")
            self.update_results(f"An error occurred while reading the file:\n{e}\n", clear=True)


    def process_transactions(self):
        """Processes the loaded transactions using the FraudDetector."""
        if not self.transactions:
            self.update_results("Please load a transaction file first.\n")
            return

        detector = FraudDetector()
        self.update_results("--- Starting Transaction Analysis ---\n\n", clear=True)

        for transaction in self.transactions:
            is_fraud, reason = detector.process_transaction(transaction)
            user_id = transaction['user_id']
            amount = transaction['amount']
            timestamp = transaction['timestamp']

            if is_fraud:
                result_line = f"[!] FRAUD ALERT   | User: {user_id:<10} | Amount: ${float(amount):<8.2f} | Reason: {reason}\n"
                self.update_results(result_line, "red")
            else:
                result_line = f"[✓] OK            | User: {user_id:<10} | Amount: ${float(amount):<8.2f} | Timestamp: {timestamp}\n"
                self.update_results(result_line, "green")
        
        self.update_results("\n--- Analysis Complete ---\n")

    def update_results(self, message, color_tag=None, clear=False):
        """Updates the text in the results box."""
        self.results_text.config(state=tk.NORMAL)
        if clear:
            self.results_text.delete(1.0, tk.END)

        # Define text colors
        self.results_text.tag_config("red", foreground="red", font=('Courier New', 10, 'bold'))
        self.results_text.tag_config("green", foreground="darkgreen")

        if color_tag:
            self.results_text.insert(tk.END, message, color_tag)
        else:
            self.results_text.insert(tk.END, message)
        
        self.results_text.see(tk.END) # Scroll to the bottom
        self.results_text.config(state=tk.DISABLED)


if __name__ == "__main__":
    root = tk.Tk()
    app = FraudApp(root)
    root.mainloop()

