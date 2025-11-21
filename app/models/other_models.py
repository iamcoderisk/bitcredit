from datetime import datetime
from app import db

class Payment(db.Model):
    """Payment model for loan repayments"""
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    payment_number = db.Column(db.String(50), unique=True, nullable=False)
    
    # References
    loan_id = db.Column(db.Integer, db.ForeignKey('loans.id'), nullable=False)
    
    # Payment details
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50))  # crypto, bank_transfer, etc.
    transaction_hash = db.Column(db.String(255))  # For crypto payments
    
    # Status
    status = db.Column(db.String(20), default='pending')
    # Status: pending, completed, failed, cancelled
    
    # Dates
    due_date = db.Column(db.DateTime, nullable=False)
    payment_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Payment {self.payment_number}>'
    
    @staticmethod
    def generate_payment_number():
        """Generate unique payment number"""
        import random
        import string
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        random_str = ''.join(random.choices(string.digits, k=4))
        return f'PAY{timestamp}{random_str}'


class Document(db.Model):
    """Document model for user document uploads"""
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # References
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    loan_id = db.Column(db.Integer, db.ForeignKey('loans.id'), nullable=True)
    
    # Document details
    document_type = db.Column(db.String(50), nullable=False)
    # Types: identity, proof_of_address, bank_statement, other
    document_name = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    file_size = db.Column(db.Integer)
    mime_type = db.Column(db.String(100))
    
    # Status
    status = db.Column(db.String(20), default='pending')
    # Status: pending, verified, rejected
    verification_notes = db.Column(db.Text)
    
    # Timestamps
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    verified_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Document {self.document_name}>'
    
    def verify(self, notes=None):
        """Mark document as verified"""
        self.status = 'verified'
        self.verified_at = datetime.utcnow()
        if notes:
            self.verification_notes = notes
    
    def reject(self, reason):
        """Reject document"""
        self.status = 'rejected'
        self.verification_notes = reason


class CryptoWallet(db.Model):
    """Crypto wallet model for managing user's crypto assets"""
    __tablename__ = 'crypto_wallets'
    
    id = db.Column(db.Integer, primary_key=True)
    
    # References
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Wallet details
    wallet_address = db.Column(db.String(255), unique=True)
    wallet_type = db.Column(db.String(20))  # BTC, ETH, USDT, etc.
    
    # Balances
    balance = db.Column(db.Float, default=0.0)
    balance_usd = db.Column(db.Float, default=0.0)
    locked_balance = db.Column(db.Float, default=0.0)  # Collateral
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<CryptoWallet {self.wallet_type} - {self.wallet_address[:10]}...>'
    
    def get_available_balance(self):
        """Get available balance (not locked as collateral)"""
        return self.balance - self.locked_balance
    
    def lock_balance(self, amount):
        """Lock balance as collateral"""
        if amount <= self.get_available_balance():
            self.locked_balance += amount
            return True
        return False
    
    def unlock_balance(self, amount):
        """Unlock collateral balance"""
        if amount <= self.locked_balance:
            self.locked_balance -= amount
            return True
        return False


class Transaction(db.Model):
    """Transaction model for tracking all financial transactions"""
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(100), unique=True, nullable=False)
    
    # References
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    loan_id = db.Column(db.Integer, db.ForeignKey('loans.id'), nullable=True)
    payment_id = db.Column(db.Integer, db.ForeignKey('payments.id'), nullable=True)
    
    # Transaction details
    transaction_type = db.Column(db.String(50), nullable=False)
    # Types: deposit, withdrawal, loan_disbursement, loan_repayment, collateral_lock, collateral_unlock
    
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), default='USD')
    crypto_amount = db.Column(db.Float)
    crypto_currency = db.Column(db.String(10))
    
    # Status
    status = db.Column(db.String(20), default='pending')
    # Status: pending, completed, failed, cancelled
    
    # Additional details
    description = db.Column(db.Text)
    transaction_hash = db.Column(db.String(255))  # Blockchain transaction hash
    fee = db.Column(db.Float, default=0.0)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Transaction {self.transaction_id}>'
    
    @staticmethod
    def generate_transaction_id():
        """Generate unique transaction ID"""
        import random
        import string
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        return f'TXN{timestamp}{random_str}'
    
    def complete(self):
        """Mark transaction as completed"""
        self.status = 'completed'
        self.completed_at = datetime.utcnow()
    
    def fail(self):
        """Mark transaction as failed"""
        self.status = 'failed'
        self.completed_at = datetime.utcnow()


# Event listeners
from sqlalchemy import event

@event.listens_for(Payment, 'before_insert')
def generate_payment_number_listener(mapper, connection, target):
    if not target.payment_number:
        target.payment_number = Payment.generate_payment_number()

@event.listens_for(Transaction, 'before_insert')
def generate_transaction_id_listener(mapper, connection, target):
    if not target.transaction_id:
        target.transaction_id = Transaction.generate_transaction_id()
