from datetime import datetime, timedelta
from app import db
from sqlalchemy import event

class Loan(db.Model):
    """Loan model for managing crypto-backed loans"""
    __tablename__ = 'loans'
    
    id = db.Column(db.Integer, primary_key=True)
    loan_number = db.Column(db.String(50), unique=True, nullable=False, index=True)
    
    # User reference
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Loan details
    amount = db.Column(db.Float, nullable=False)
    duration_months = db.Column(db.Integer, nullable=False)  # in months
    interest_rate = db.Column(db.Float, default=0.07)  # 7% per annum
    monthly_payment = db.Column(db.Float, nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    total_interest = db.Column(db.Float, nullable=False)
    amount_paid = db.Column(db.Float, default=0.0)
    
    # Collateral details
    collateral_type = db.Column(db.String(20))  # BTC, ETH, USDT, etc.
    collateral_amount = db.Column(db.Float)
    collateral_value_usd = db.Column(db.Float)
    ltv_ratio = db.Column(db.Float)  # Loan-to-value ratio
    
    # Status and dates
    status = db.Column(db.String(20), default='pending', index=True)
    # Status: pending, approved, active, completed, rejected, defaulted
    
    application_date = db.Column(db.DateTime, default=datetime.utcnow)
    approval_date = db.Column(db.DateTime)
    disbursement_date = db.Column(db.DateTime)
    due_date = db.Column(db.DateTime)
    completion_date = db.Column(db.DateTime)
    
    # Additional details
    purpose = db.Column(db.Text)
    admin_notes = db.Column(db.Text)
    rejection_reason = db.Column(db.Text)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    payments = db.relationship('Payment', backref='loan', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Loan {self.loan_number}>'
    
    @staticmethod
    def generate_loan_number():
        """Generate unique loan number"""
        import random
        import string
        timestamp = datetime.utcnow().strftime('%Y%m%d')
        random_str = ''.join(random.choices(string.digits, k=6))
        return f'BCL{timestamp}{random_str}'
    
    def calculate_payments(self):
        """Calculate monthly payment, total amount, and total interest"""
        principal = self.amount
        months = self.duration_months
        annual_rate = self.interest_rate
        monthly_rate = annual_rate / 12
        
        # Calculate monthly payment using amortization formula
        if monthly_rate > 0:
            monthly_payment = principal * (monthly_rate * (1 + monthly_rate) ** months) / \
                            ((1 + monthly_rate) ** months - 1)
        else:
            monthly_payment = principal / months
        
        total_amount = monthly_payment * months
        total_interest = total_amount - principal
        
        self.monthly_payment = round(monthly_payment, 2)
        self.total_amount = round(total_amount, 2)
        self.total_interest = round(total_interest, 2)
    
    def approve(self):
        """Approve loan application"""
        self.status = 'approved'
        self.approval_date = datetime.utcnow()
    
    def disburse(self):
        """Mark loan as disbursed and active"""
        self.status = 'active'
        self.disbursement_date = datetime.utcnow()
        self.due_date = datetime.utcnow() + timedelta(days=30 * self.duration_months)
    
    def reject(self, reason):
        """Reject loan application"""
        self.status = 'rejected'
        self.rejection_reason = reason
    
    def complete(self):
        """Mark loan as completed"""
        self.status = 'completed'
        self.completion_date = datetime.utcnow()
    
    def get_remaining_balance(self):
        """Get remaining balance"""
        return self.total_amount - self.amount_paid
    
    def get_progress_percentage(self):
        """Get repayment progress percentage"""
        if self.total_amount == 0:
            return 0
        return (self.amount_paid / self.total_amount) * 100
    
    def get_payments_made(self):
        """Get number of payments made"""
        return self.payments.filter_by(status='completed').count()
    
    def get_remaining_payments(self):
        """Get number of remaining payments"""
        return self.duration_months - self.get_payments_made()
    
    def is_overdue(self):
        """Check if loan is overdue"""
        if self.status == 'active' and self.due_date:
            return datetime.utcnow() > self.due_date
        return False
    
    def to_dict(self):
        """Convert loan to dictionary"""
        return {
            'id': self.id,
            'loan_number': self.loan_number,
            'amount': self.amount,
            'duration_months': self.duration_months,
            'monthly_payment': self.monthly_payment,
            'total_amount': self.total_amount,
            'total_interest': self.total_interest,
            'amount_paid': self.amount_paid,
            'remaining_balance': self.get_remaining_balance(),
            'progress_percentage': self.get_progress_percentage(),
            'status': self.status,
            'application_date': self.application_date.isoformat() if self.application_date else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'collateral_type': self.collateral_type,
            'collateral_amount': self.collateral_amount,
        }

# Event listener to generate loan number before insert
@event.listens_for(Loan, 'before_insert')
def generate_loan_number_listener(mapper, connection, target):
    if not target.loan_number:
        target.loan_number = Loan.generate_loan_number()
