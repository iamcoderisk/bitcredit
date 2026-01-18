from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
import pyotp

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(20))
    country = db.Column(db.String(50))
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    two_factor_enabled = db.Column(db.Boolean, default=False)
    two_factor_secret = db.Column(db.String(32))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Relationships
    loans = db.relationship('Loan', backref='borrower', lazy='dynamic', cascade='all, delete-orphan')
    transactions = db.relationship('Transaction', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def enable_2fa(self):
        """Enable two-factor authentication"""
        self.two_factor_secret = pyotp.random_base32()
        self.two_factor_enabled = True
        return self.two_factor_secret
    
    def get_2fa_uri(self):
        """Get URI for QR code generation"""
        if self.two_factor_secret:
            return pyotp.totp.TOTP(self.two_factor_secret).provisioning_uri(
                name=self.email,
                issuer_name='BitCredit Africa'
            )
        return None
    
    def verify_2fa_token(self, token):
        """Verify 2FA token"""
        if not self.two_factor_enabled or not self.two_factor_secret:
            return False
        totp = pyotp.TOTP(self.two_factor_secret)
        return totp.verify(token, valid_window=1)
    
    def disable_2fa(self):
        """Disable two-factor authentication"""
        self.two_factor_enabled = False
        self.two_factor_secret = None
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    @property
    def total_borrowed(self):
        """Total amount borrowed across all loans"""
        return sum(loan.amount for loan in self.loans)
    
    @property
    def active_loans(self):
        """Get all active loans"""
        return self.loans.filter(Loan.status.in_(['pending', 'approved', 'active'])).all()
    
    @property
    def total_outstanding(self):
        """Total outstanding balance across all active loans"""
        return sum(loan.outstanding_balance for loan in self.active_loans)
    
    def __repr__(self):
        return f'<User {self.email}>'


class Loan(db.Model):
    __tablename__ = 'loans'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    loan_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    amount = db.Column(db.Float, nullable=False)
    interest_rate = db.Column(db.Float, default=7.0)
    term_months = db.Column(db.Integer, nullable=False)  # Loan duration in months
    monthly_payment = db.Column(db.Float, nullable=False)
    total_repayment = db.Column(db.Float, nullable=False)
    outstanding_balance = db.Column(db.Float, nullable=False)
    collateral_type = db.Column(db.String(20))  # BTC, ETH, USDT, etc.
    collateral_amount = db.Column(db.Float, nullable=False)
    collateral_value_usd = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending', index=True)  # pending, approved, active, completed, rejected, defaulted
    purpose = db.Column(db.Text)
    next_payment_date = db.Column(db.Date)
    approval_date = db.Column(db.DateTime)
    disbursement_date = db.Column(db.DateTime)
    completion_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    transactions = db.relationship('Transaction', backref='loan', lazy='dynamic', cascade='all, delete-orphan')
    
    @property
    def paid_amount(self):
        """Calculate total amount paid"""
        return sum(t.amount for t in self.transactions.filter_by(transaction_type='payment'))
    
    @property
    def progress_percentage(self):
        """Calculate loan repayment progress"""
        if self.total_repayment == 0:
            return 0
        return (self.paid_amount / self.total_repayment) * 100
    
    @property
    def is_overdue(self):
        """Check if loan payment is overdue"""
        if self.next_payment_date and self.status == 'active':
            return datetime.now().date() > self.next_payment_date
        return False
    
    def __repr__(self):
        return f'<Loan {self.loan_number}>'


class Transaction(db.Model):
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    loan_id = db.Column(db.Integer, db.ForeignKey('loans.id'), index=True)
    transaction_number = db.Column(db.String(30), unique=True, nullable=False, index=True)
    transaction_type = db.Column(db.String(20), nullable=False)  # payment, disbursement, fee, withdrawal
    amount = db.Column(db.Float, nullable=False)
    currency = db.Column(db.String(10), default='USD')
    status = db.Column(db.String(20), default='pending')  # pending, completed, failed
    description = db.Column(db.Text)
    payment_method = db.Column(db.String(50))
    reference = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<Transaction {self.transaction_number}>'


class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(50))  # payment_reminder, loan_approved, system, etc.
    is_read = db.Column(db.Boolean, default=False, index=True)
    link = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<Notification {self.title}>'


class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), index=True)
    action = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<ActivityLog {self.action}>'
