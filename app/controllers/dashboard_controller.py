from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, session
from app import db
from app.models.models import User, Loan, Transaction, Notification
from datetime import datetime, timedelta
from calendar import monthrange
from functools import wraps

dashboard_bp = Blueprint('dashboard', __name__)


def get_current_user():
    """Helper to get current user from session"""
    user_id = session.get('user_id')
    if not user_id:
        return None
    return User.query.get(user_id)


def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('user_id'):
            flash('Please log in to access this page.', 'error')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def get_monthly_data(user_id):
    """Get monthly transaction data for charts"""
    monthly_data = []
    today = datetime.utcnow()
    
    for i in range(5, -1, -1):
        month_date = today - timedelta(days=30 * i)
        month_name = month_date.strftime('%b')
        
        start_of_month = month_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        _, last_day = monthrange(month_date.year, month_date.month)
        end_of_month = start_of_month.replace(day=last_day, hour=23, minute=59, second=59)
        
        disbursements = db.session.query(db.func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'disbursement',
            Transaction.created_at >= start_of_month,
            Transaction.created_at <= end_of_month
        ).scalar() or 0
        
        payments = db.session.query(db.func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'payment',
            Transaction.created_at >= start_of_month,
            Transaction.created_at <= end_of_month
        ).scalar() or 0
        
        monthly_data.append({
            'month': month_name,
            'disbursements': float(disbursements),
            'payments': float(payments)
        })
    
    return monthly_data


@dashboard_bp.route('/')
@login_required
def index():
    user = get_current_user()
    if not user:
        session.clear()
        flash('Session expired. Please login again.', 'error')
        return redirect(url_for('auth.login'))
    
    all_loans = Loan.query.filter_by(user_id=user.id).all()
    active_loans = [loan for loan in all_loans if loan.status in ['active', 'approved', 'pending']]
    
    total_borrowed = sum(loan.amount for loan in all_loans if loan.status in ['active', 'approved', 'completed'])
    total_outstanding = sum(loan.outstanding_balance for loan in active_loans if loan.status == 'active')
    available_balance = 0.0
    
    next_payment = None
    next_payment_amount = 0.0
    for loan in active_loans:
        if loan.next_payment_date and loan.status == 'active':
            if next_payment is None or loan.next_payment_date < next_payment:
                next_payment = loan.next_payment_date
                next_payment_amount = loan.monthly_payment
    
    recent_transactions = Transaction.query.filter_by(user_id=user.id).order_by(
        Transaction.created_at.desc()
    ).limit(5).all()
    
    monthly_data = get_monthly_data(user.id)
    
    unread_notifications = Notification.query.filter_by(
        user_id=user.id, is_read=False
    ).count()
    
    return render_template('dashboard/index.html',
        user=user,
        current_user=user,
        loans=all_loans,
        active_loans=active_loans,
        recent_transactions=recent_transactions,
        total_borrowed=total_borrowed,
        total_outstanding=total_outstanding,
        available_balance=available_balance,
        next_payment=next_payment,
        next_payment_amount=next_payment_amount,
        monthly_data=monthly_data,
        unread_notifications=unread_notifications
    )


@dashboard_bp.route('/test')
def test():
    return f"<h1>Dashboard Working!</h1><p>Session: {dict(session)}</p>"


@dashboard_bp.route('/loans')
@login_required
def loans():
    user = get_current_user()
    all_loans = Loan.query.filter_by(user_id=user.id).order_by(Loan.created_at.desc()).all()
    active_loans = [loan for loan in all_loans if loan.status in ['active', 'approved', 'pending']]
    
    return render_template('dashboard/loans.html',
        user=user,
        current_user=user,
        loans=all_loans,
        active_loans=active_loans,
        unread_notifications=Notification.query.filter_by(user_id=user.id, is_read=False).count()
    )


@dashboard_bp.route('/loans/apply', methods=['GET', 'POST'])
@login_required
def apply_loan():
    user = get_current_user()
    
    if request.method == 'POST':
        print("=== LOAN APPLICATION RECEIVED ===")
        print(f"Form data: {request.form}")
        
        try:
            amount = float(request.form.get('amount', 0))
            term_months = int(request.form.get('term_months', 12))
            collateral_type = request.form.get('collateral_type', 'BTC')
            collateral_amount = float(request.form.get('collateral_amount', 0))
            purpose = request.form.get('purpose', '')
            
            print(f"Parsed: amount={amount}, term={term_months}, collateral={collateral_type} {collateral_amount}")
            
            if amount < 100 or amount > 112500:
                flash('Loan amount must be between $100 and $112,500', 'error')
                return redirect(url_for('dashboard.apply_loan'))
            
            interest_rate = 7.0
            total_interest = (amount * interest_rate / 100) * (term_months / 12)
            total_repayment = amount + total_interest
            monthly_payment = total_repayment / term_months
            collateral_value_usd = collateral_amount * 50000
            
            import random
            loan_number = f"BC{datetime.now().strftime('%Y%m')}{random.randint(1000, 9999)}"
            
            new_loan = Loan(
                user_id=user.id,
                loan_number=loan_number,
                amount=amount,
                interest_rate=interest_rate,
                term_months=term_months,
                monthly_payment=monthly_payment,
                total_repayment=total_repayment,
                outstanding_balance=total_repayment,
                collateral_type=collateral_type,
                collateral_amount=collateral_amount,
                collateral_value_usd=collateral_value_usd,
                status='pending',
                purpose=purpose
            )
            
            db.session.add(new_loan)
            db.session.commit()
            
            print(f"=== LOAN CREATED: {loan_number} ===")
            flash('Loan application submitted successfully!', 'success')
            return redirect(url_for('dashboard.loans'))
            
        except Exception as e:
            db.session.rollback()
            print(f"Loan application error: {e}")
            import traceback
            traceback.print_exc()
            flash('Error submitting loan application. Please try again.', 'error')
    
    active_loans = Loan.query.filter(
        Loan.user_id == user.id,
        Loan.status.in_(['active', 'approved', 'pending'])
    ).all()
    
    return render_template('dashboard/apply_loan.html',
        user=user,
        current_user=user,
        active_loans=active_loans,
        unread_notifications=Notification.query.filter_by(user_id=user.id, is_read=False).count()
    )


@dashboard_bp.route('/loans/<int:loan_id>')
@login_required
def loan_detail(loan_id):
    user = get_current_user()
    loan = Loan.query.filter_by(id=loan_id, user_id=user.id).first()
    
    if not loan:
        flash('Loan not found', 'error')
        return redirect(url_for('dashboard.loans'))
    
    transactions = Transaction.query.filter_by(loan_id=loan_id).order_by(
        Transaction.created_at.desc()
    ).all()
    
    active_loans = Loan.query.filter(
        Loan.user_id == user.id,
        Loan.status.in_(['active', 'approved', 'pending'])
    ).all()
    
    return render_template('dashboard/loan_detail.html',
        user=user,
        current_user=user,
        loan=loan,
        transactions=transactions,
        active_loans=active_loans,
        unread_notifications=Notification.query.filter_by(user_id=user.id, is_read=False).count()
    )


@dashboard_bp.route('/transactions')
@login_required
def transactions():
    user = get_current_user()
    all_transactions = Transaction.query.filter_by(user_id=user.id).order_by(
        Transaction.created_at.desc()
    ).all()
    
    active_loans = Loan.query.filter(
        Loan.user_id == user.id,
        Loan.status.in_(['active', 'approved', 'pending'])
    ).all()
    
    return render_template('dashboard/transactions.html',
        user=user,
        current_user=user,
        transactions=all_transactions,
        active_loans=active_loans,
        unread_notifications=Notification.query.filter_by(user_id=user.id, is_read=False).count()
    )


@dashboard_bp.route('/withdrawal', methods=['GET', 'POST'])
@login_required
def withdrawal():
    user = get_current_user()
    
    if request.method == 'POST':
        flash('Withdrawal request submitted successfully!', 'success')
        return redirect(url_for('dashboard.index'))
    
    active_loans = Loan.query.filter(
        Loan.user_id == user.id,
        Loan.status.in_(['active', 'approved', 'pending'])
    ).all()
    
    return render_template('dashboard/withdrawal.html',
        user=user,
        current_user=user,
        active_loans=active_loans,
        available_balance=0.0,
        unread_notifications=Notification.query.filter_by(user_id=user.id, is_read=False).count()
    )


@dashboard_bp.route('/notifications')
@login_required
def notifications():
    user = get_current_user()
    all_notifications = Notification.query.filter_by(user_id=user.id).order_by(
        Notification.created_at.desc()
    ).all()
    
    active_loans = Loan.query.filter(
        Loan.user_id == user.id,
        Loan.status.in_(['active', 'approved', 'pending'])
    ).all()
    
    return render_template('dashboard/notifications.html',
        user=user,
        current_user=user,
        notifications=all_notifications,
        active_loans=active_loans,
        unread_notifications=Notification.query.filter_by(user_id=user.id, is_read=False).count()
    )


@dashboard_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    user = get_current_user()
    
    active_loans = Loan.query.filter(
        Loan.user_id == user.id,
        Loan.status.in_(['active', 'approved', 'pending'])
    ).all()
    
    return render_template('dashboard/settings.html',
        user=user,
        current_user=user,
        active_loans=active_loans,
        unread_notifications=Notification.query.filter_by(user_id=user.id, is_read=False).count()
    )


@dashboard_bp.route('/settings/change-password', methods=['POST'])
@login_required
def change_password():
    user = get_current_user()
    
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if not user.check_password(current_password):
        flash('Current password is incorrect', 'error')
        return redirect(url_for('dashboard.settings'))
    
    if new_password != confirm_password:
        flash('New passwords do not match', 'error')
        return redirect(url_for('dashboard.settings'))
    
    user.set_password(new_password)
    db.session.commit()
    
    flash('Password changed successfully', 'success')
    return redirect(url_for('dashboard.settings'))


@dashboard_bp.route('/settings/enable-2fa', methods=['POST'])
@login_required
def enable_2fa():
    user = get_current_user()
    secret = user.enable_2fa()
    db.session.commit()
    return jsonify({'success': True, 'secret': secret, 'qr_uri': user.get_2fa_uri()})


@dashboard_bp.route('/settings/verify-2fa', methods=['POST'])
@login_required
def verify_and_enable_2fa():
    user = get_current_user()
    token = request.form.get('token')
    
    if user.verify_2fa_token(token):
        db.session.commit()
        flash('Two-factor authentication enabled successfully', 'success')
    else:
        user.disable_2fa()
        db.session.commit()
        flash('Invalid verification code.', 'error')
    
    return redirect(url_for('dashboard.settings'))


@dashboard_bp.route('/settings/disable-2fa', methods=['POST'])
@login_required
def disable_2fa():
    user = get_current_user()
    user.disable_2fa()
    db.session.commit()
    flash('Two-factor authentication disabled', 'success')
    return redirect(url_for('dashboard.settings'))


@dashboard_bp.route('/api/stats')
@login_required
def api_stats():
    user = get_current_user()
    loans = Loan.query.filter_by(user_id=user.id).all()
    active_loans = [loan for loan in loans if loan.status in ['active', 'approved']]
    
    return jsonify({
        'total_borrowed': sum(loan.amount for loan in loans if loan.status in ['active', 'approved', 'completed']),
        'total_outstanding': sum(loan.outstanding_balance for loan in active_loans),
        'active_loans': len(active_loans),
        'available_balance': 0.0
    })
