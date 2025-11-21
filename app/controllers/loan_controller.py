from flask import current_app
from app import db
from app.models import Loan, Payment, Transaction
from datetime import datetime, timedelta

class LoanController:
    """Controller for loan operations"""
    
    @staticmethod
    def create_loan_application(user, form_data):
        """Create a new loan application"""
        try:
            # Create loan
            loan = Loan(
                user_id=user.id,
                amount=float(form_data['amount']),
                duration_months=int(form_data['duration']),
                interest_rate=current_app.config['INTEREST_RATE'],
                collateral_type=form_data.get('collateral_type'),
                collateral_amount=float(form_data.get('collateral_amount', 0)),
                purpose=form_data.get('purpose'),
                status='pending'
            )
            
            # Calculate payments
            loan.calculate_payments()
            
            db.session.add(loan)
            db.session.commit()
            
            return {
                'success': True,
                'message': 'Loan application submitted successfully',
                'loan': loan
            }
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Loan creation error: {str(e)}')
            return {'success': False, 'message': 'Error creating loan application'}
    
    @staticmethod
    def get_user_loans(user, status=None):
        """Get user's loans"""
        query = Loan.query.filter_by(user_id=user.id)
        
        if status:
            query = query.filter_by(status=status)
        
        return query.order_by(Loan.created_at.desc()).all()
    
    @staticmethod
    def get_loan_by_id(loan_id, user_id):
        """Get loan by ID for a specific user"""
        return Loan.query.filter_by(id=loan_id, user_id=user_id).first()
    
    @staticmethod
    def get_loan_statistics(user):
        """Get loan statistics for user"""
        all_loans = Loan.query.filter_by(user_id=user.id).all()
        
        total_loans = len(all_loans)
        active_loans = len([l for l in all_loans if l.status == 'active'])
        pending_loans = len([l for l in all_loans if l.status == 'pending'])
        completed_loans = len([l for l in all_loans if l.status == 'completed'])
        
        total_borrowed = sum([l.amount for l in all_loans if l.status in ['active', 'completed']])
        total_repaid = sum([l.amount_paid for l in all_loans])
        outstanding = sum([l.get_remaining_balance() for l in all_loans if l.status == 'active'])
        
        return {
            'total_loans': total_loans,
            'active_loans': active_loans,
            'pending_loans': pending_loans,
            'completed_loans': completed_loans,
            'total_borrowed': total_borrowed,
            'total_repaid': total_repaid,
            'outstanding': outstanding
        }
    
    @staticmethod
    def make_payment(loan_id, amount, payment_method='crypto'):
        """Make a payment towards a loan"""
        try:
            loan = Loan.query.get(loan_id)
            if not loan:
                return {'success': False, 'message': 'Loan not found'}
            
            if loan.status != 'active':
                return {'success': False, 'message': 'Loan is not active'}
            
            # Create payment record
            payment = Payment(
                loan_id=loan.id,
                amount=amount,
                payment_method=payment_method,
                status='completed',
                due_date=datetime.utcnow(),
                payment_date=datetime.utcnow()
            )
            
            # Update loan amount paid
            loan.amount_paid += amount
            
            # Check if loan is fully paid
            if loan.amount_paid >= loan.total_amount:
                loan.complete()
            
            # Create transaction record
            transaction = Transaction(
                user_id=loan.user_id,
                loan_id=loan.id,
                payment_id=payment.id,
                transaction_type='loan_repayment',
                amount=amount,
                status='completed',
                description=f'Payment for loan {loan.loan_number}'
            )
            transaction.complete()
            
            db.session.add(payment)
            db.session.add(transaction)
            db.session.commit()
            
            return {
                'success': True,
                'message': 'Payment processed successfully',
                'payment': payment,
                'loan': loan
            }
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Payment error: {str(e)}')
            return {'success': False, 'message': 'Error processing payment'}
