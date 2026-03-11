import datetime

class FraudDetector:
    """
    This class contains the logic for detecting fraudulent transactions.
    It uses dictionaries (hash maps) for efficient data storage and retrieval,
    which is a key concept from Data Structures and Algorithms (DSA).
    """
    def __init__(self, high_value_threshold=1000, rapid_transaction_minutes=2):
        # Using dictionaries (hash maps) for O(1) average time complexity for lookups.
        self.user_transactions = {}
        self.high_value_threshold = high_value_threshold
        self.rapid_transaction_minutes = rapid_transaction_minutes

    def process_transaction(self, transaction):
        """
        Processes a single transaction and checks for fraudulent patterns.

        Args:
            transaction (dict): A dictionary representing a transaction.
                                 e.g., {'user_id': 'user1', 'amount': 150.0, 'timestamp': '2023-10-27T10:00:00Z'}

        Returns:
            A tuple (is_fraudulent, reason).
            is_fraudulent (bool): True if the transaction is flagged as fraudulent.
            reason (str): The reason for the fraud flag.
        """
        user_id = transaction['user_id']
        amount = float(transaction['amount'])
        # Convert string timestamp to a datetime object for comparison.
        timestamp = datetime.datetime.fromisoformat(transaction['timestamp'].replace('Z', '+00:00'))

        # Rule 1: High-Value Transaction Check
        if amount > self.high_value_threshold:
            return (True, f"High value transaction: ${amount:.2f}")

        # Check user history for other rules
        if user_id in self.user_transactions:
            # Get the user's last transaction for comparison
            last_transaction = self.user_transactions[user_id][-1]
            last_timestamp = datetime.datetime.fromisoformat(last_transaction['timestamp'].replace('Z', '+00:00'))
            
            # Rule 2: Rapid Transaction Check
            time_difference = (timestamp - last_timestamp).total_seconds() / 60
            if time_difference < self.rapid_transaction_minutes:
                return (True, f"Rapid transaction: Occurred within {self.rapid_transaction_minutes} minutes of the last one.")

        # If no fraud is detected, add the transaction to the user's history and return False.
        if user_id not in self.user_transactions:
            self.user_transactions[user_id] = []
        
        self.user_transactions[user_id].append(transaction)
        
        return (False, "No fraudulent activity detected.")
