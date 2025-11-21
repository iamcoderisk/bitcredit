from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.models.models import User, Loan, Transaction, Notification, ActivityLog
from app import db
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import random
import string
import qrcode
import io
import base64

dashboard_bp = Blueprint('dashboard', __name__)

def generate_loan_number():
    """Generate unique loan number"""
    prefix = 'LN'
    timestamp = datetime.now().strftime('%Y%m%d')
    random_str = ''.join(random.choices(string.digits, k=6))
    return f"{prefix}{timestamp}{random_str}"

def generate_transaction_number():
    """Generate unique transaction number"""
    prefix = 'TXN'
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_str = ''.join(random.choices(string.digits, k=4))
    return f"{prefix}{timestamp}{random_str}"

def calculate_loan_details(amount, interest_rate, term_months):
    """Calculate loan payment details"""
    monthly_rate = interest_rate / 100 / 12
    if monthly_rate == 0:
        monthly_payment = amount / term_months
    else:
        monthly_payment = amount * (monthly_rate * (1 + monthly_rate) ** term_months) / \
                         ((1 + monthly_rate) ** term_months - 1)
    
    total_repayment = monthly_payment * term_months
    return {
        'monthly_payment': round(monthly_payment, 2),
        'total_repayment': round(total_repayment, 2),
        'total_interest': round(total_repayment - amount, 2)
    }

@dashboard_bp.route('/')
@login_required
def index():
    """Dashboard home"""
    # Get user's loans
    loans = current_user.loans.order_by(Loan.created_at.desc()).all()
    active_loans = [loan for loan in loans if loan.status in ['active', 'approved']]
    
    # Get recent transactions
    recent_transactions = current_user.transactions.order_by(
        Transaction.created_at.desc()
    ).limit(10).all()
    
    # Get unread notifications
    unread_notifications = current_user.notifications.filter_by(is_read=False).count()
    
    # Calculate statistics
    total_borrowed = sum(loan.amount for loan in loans if loan.status != 'rejected')
    total_outstanding = sum(loan.outstanding_balance for loan in active_loans)
    total_paid = sum(loan.paid_amount for loan in active_loans)
    
    # Get next payment due
    next_payment = None
    next_payment_amount = 0
    if active_loans:
        upcoming_loans = sorted(
            [l for l in active_loans if l.next_payment_date],
            key=lambda x: x.next_payment_date
        )
        if upcoming_loans:
            next_payment = upcoming_loans[0].next_payment_date
            next_payment_amount = upcoming_loans[0].monthly_payment
    
    # Calculate available balance (mock calculation)
    total_collateral_value = sum(loan.collateral_value_usd for loan in active_loans)
    available_balance = total_collateral_value - total_outstanding if total_collateral_value > total_outstanding else 0
    
    # Get monthly transaction data for charts (last 6 months)
    monthly_data = get_monthly_transaction_data(current_user.id)
    
    return render_template('dashboard/index.html',
                         loans=loans,
                         active_loans=active_loans,
                         recent_transactions=recent_transactions,
                         unread_notifications=unread_notifications,
                         total_borrowed=total_borrowed,
                         total_outstanding=total_outstanding,
                         total_paid=total_paid,
                         next_payment=next_payment,
                         next_payment_amount=next_payment_amount,
                         available_balance=available_balance,
                         monthly_data=monthly_data)

def get_monthly_transaction_data(user_id, months=6):
    """Get transaction data for the last N months for charts"""
    data = {'labels': [], 'payments': [], 'withdrawals': []}
    
    end_date = datetime.now()
    start_date = end_date - relativedelta(months=months)
    
    for i in range(months):
        month_date = start_date + relativedelta(months=i)
        month_start = month_date.replace(day=1)
        month_end = (month_start + relativedelta(months=1)) - timedelta(days=1)
        
        # Get payments for this month
        payments = db.session.query(db.func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'payment',
            Transaction.status == 'completed',
            Transaction.created_at >= month_start,
            Transaction.created_at <= month_end
        ).scalar() or 0
        
        # Get withdrawals for this month
        withdrawals = db.session.query(db.func.sum(Transaction.amount)).filter(
            Transaction.user_id == user_id,
            Transaction.transaction_type == 'withdrawal',
            Transaction.status == 'completed',
            Transaction.created_at >= month_start,
            Transaction.created_at <= month_end
        ).scalar() or 0
        
        data['labels'].append(month_date.strftime('%b'))
        data['payments'].append(float(payments))
        data['withdrawals'].append(float(withdrawals))
    
    return data

@dashboard_bp.route('/loans')
@login_required
def loans():
    """View all loans"""
    all_loans = current_user.loans.order_by(Loan.created_at.desc()).all()
    return render_template('dashboard/loans.html', loans=all_loans)

@dashboard_bp.route('/loans/apply', methods=['GET', 'POST'])
@login_required
def apply_loan():
    """Apply for a new loan"""
    if request.method == 'POST':
        try:
            data = request.get_json() if request.is_json else request.form
            
            amount = float(data.get('amount', 0))
            term_months = int(data.get('term_months', 12))
            collateral_type = data.get('collateral_type', '').upper()
            collateral_amount = float(data.get('collateral_amount', 0))
            purpose = data.get('purpose', '')
            
            # Validate input
            from flask import current_app
            if amount < current_app.config['MIN_LOAN_AMOUNT']:
                raise ValueError(f"Minimum loan amount is ${current_app.config['MIN_LOAN_AMOUNT']}")
            if amount > current_app.config['MAX_LOAN_AMOUNT']:
                raise ValueError(f"Maximum loan amount is ${current_app.config['MAX_LOAN_AMOUNT']}")
            
            # Calculate loan details
            interest_rate = current_app.config['DEFAULT_LOAN_INTEREST_RATE']
            loan_details = calculate_loan_details(amount, interest_rate, term_months)
            
            # Mock collateral value (in production, fetch from crypto API)
            collateral_value_usd = collateral_amount * get_crypto_price(collateral_type)
            
            # Validate collateral is sufficient
            required_collateral = amount * (current_app.config['COLLATERAL_RATIO'] / 100)
            if collateral_value_usd < required_collateral:
                raise ValueError(f"Insufficient collateral. Required: ${required_collateral:.2f}")
            
            # Create loan
            loan = Loan(
                user_id=current_user.id,
                loan_number=generate_loan_number(),
                amount=amount,
                interest_rate=interest_rate,
                term_months=term_months,
                monthly_payment=loan_details['monthly_payment'],
                total_repayment=loan_details['total_repayment'],
                outstanding_balance=loan_details['total_repayment'],
                collateral_type=collateral_type,
                collateral_amount=collateral_amount,
                collateral_value_usd=collateral_value_usd,
                purpose=purpose,
                status='pending'
            )
            
            db.session.add(loan)
            db.session.commit()
            
            # Create notification
            notification = Notification(
                user_id=current_user.id,
                title='Loan Application Submitted',
                message=f'Your loan application for ${amount:.2f} has been submitted and is under review.',
                notification_type='loan_application'
            )
            db.session.add(notification)
            
            # Log activity
            log = ActivityLog(
                user_id=current_user.id,
                action='loan_applied',
                description=f'Loan application submitted: {loan.loan_number}',
                ip_address=request.remote_addr,
                user_agent=request.user_agent.string
            )
            db.session.add(log)
            db.session.commit()
            
            if request.is_json:
                return jsonify({
                    'success': True,
                    'message': 'Loan application submitted successfully!',
                    'loan_number': loan.loan_number,
                    'redirect': url_for('dashboard.loan_detail', loan_id=loan.id)
                }), 201
            
            flash('Loan application submitted successfully! We will review it shortly.', 'success')
            return redirect(url_for('dashboard.loan_detail', loan_id=loan.id))
            
        except ValueError as e:
            if request.is_json:
                return jsonify({'success': False, 'message': str(e)}), 400
            flash(str(e), 'error')
        except Exception as e:
            db.session.rollback()
            if request.is_json:
                return jsonify({'success': False, 'message': 'Application failed'}), 500
            flash('An error occurred. Please try again.', 'error')
    
    return render_template('dashboard/apply_loan.html')

def get_crypto_price(crypto_symbol):
    """Get mock crypto price (in production, use real API)"""
    prices = {
        'BTC': 45000.00,
        'ETH': 2500.00,
        'USDT': 1.00,
        'BNB': 350.00,
        'USDC': 1.00
    }
    return prices.get(crypto_symbol, 1.00)

@dashboard_bp.route('/loans/<int:loan_id>')
@login_required
def loan_detail(loan_id):
    """View loan details"""
    loan = Loan.query.get_or_404(loan_id)
    
    # Ensure user owns this loan
    if loan.user_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('dashboard.loans'))
    
    # Get loan transactions
    loan_transactions = loan.transactions.order_by(Transaction.created_at.desc()).all()
    
    return render_template('dashboard/loan_detail.html',
                         loan=loan,
                         transactions=loan_transactions)

@dashboard_bp.route('/transactions')
@login_required
def transactions():
    """View all transactions"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    pagination = current_user.transactions.order_by(
        Transaction.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    return render_template('dashboard/transactions.html',
                         transactions=pagination.items,
                         pagination=pagination)

@dashboard_bp.route('/withdrawal', methods=['GET', 'POST'])
@login_required
def withdrawal():
    """Request withdrawal"""
    if request.method == 'POST':
        try:
            data = request.get_json() if request.is_json else request.form
            
            amount = float(data.get('amount', 0))
            wallet_address = data.get('wallet_address', '').strip()
            currency = data.get('currency', 'USD').upper()
            
            if amount <= 0:
                raise ValueError('Invalid withdrawal amount')
            
            # Check available balance (mock calculation)
            active_loans = [l for l in current_user.loans if l.status in ['active', 'approved']]
            total_collateral_value = sum(loan.collateral_value_usd for loan in active_loans)
            total_outstanding = sum(loan.outstanding_balance for loan in active_loans)
            available_balance = total_collateral_value - total_outstanding
            
            if amount > available_balance:
                raise ValueError('Insufficient balance')
            
            # Create withdrawal transaction
            transaction = Transaction(
                user_id=current_user.id,
                transaction_number=generate_transaction_number(),
                transaction_type='withdrawal',
                amount=amount,
                currency=currency,
                status='pending',
                description=f'Withdrawal to {wallet_address}',
                reference=wallet_address
            )
            
            db.session.add(transaction)
            
            # Create notification
            notification = Notification(
                user_id=current_user.id,
                title='Withdrawal Request Submitted',
                message=f'Your withdrawal request for ${amount:.2f} is being processed.',
                notification_type='withdrawal'
            )
            db.session.add(notification)
            
            # Log activity
            log = ActivityLog(
                user_id=current_user.id,
                action='withdrawal_requested',
                description=f'Withdrawal requested: {transaction.transaction_number}',
                ip_address=request.remote_addr,
                user_agent=request.user_agent.string
            )
            db.session.add(log)
            db.session.commit()
            
            if request.is_json:
                return jsonify({
                    'success': True,
                    'message': 'Withdrawal request submitted successfully!',
                    'transaction_number': transaction.transaction_number
                }), 201
            
            flash('Withdrawal request submitted successfully!', 'success')
            return redirect(url_for('dashboard.transactions'))
            
        except ValueError as e:
            if request.is_json:
                return jsonify({'success': False, 'message': str(e)}), 400
            flash(str(e), 'error')
        except Exception as e:
            db.session.rollback()
            if request.is_json:
                return jsonify({'success': False, 'message': 'Withdrawal failed'}), 500
            flash('An error occurred. Please try again.', 'error')
    
    # Calculate available balance
    active_loans = [l for l in current_user.loans if l.status in ['active', 'approved']]
    total_collateral_value = sum(loan.collateral_value_usd for loan in active_loans)
    total_outstanding = sum(loan.outstanding_balance for loan in active_loans)
    available_balance = total_collateral_value - total_outstanding if total_collateral_value > total_outstanding else 0
    
    return render_template('dashboard/withdrawal.html', available_balance=available_balance)

@dashboard_bp.route('/notifications')
@login_required
def notifications():
    """View all notifications"""
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    pagination = current_user.notifications.order_by(
        Notification.created_at.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)
    
    # Mark notifications as read
    for notification in pagination.items:
        if not notification.is_read:
            notification.is_read = True
    db.session.commit()
    
    return render_template('dashboard/notifications.html',
                         notifications=pagination.items,
                         pagination=pagination)

@dashboard_bp.route('/settings')
@login_required
def settings():
    """User settings"""
    return render_template('dashboard/settings.html')

@dashboard_bp.route('/settings/change-password', methods=['POST'])
@login_required
def change_password():
    """Change user password"""
    try:
        data = request.get_json() if request.is_json else request.form
        
        current_password = data.get('current_password', '')
        new_password = data.get('new_password', '')
        confirm_password = data.get('confirm_password', '')
        
        # Verify current password
        if not current_user.check_password(current_password):
            raise ValueError('Current password is incorrect')
        
        # Validate new password
        if len(new_password) < 8:
            raise ValueError('Password must be at least 8 characters long')
        
        if new_password != confirm_password:
            raise ValueError('Passwords do not match')
        
        # Update password
        current_user.set_password(new_password)
        
        # Log activity
        log = ActivityLog(
            user_id=current_user.id,
            action='password_changed',
            description='User changed password',
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string
        )
        db.session.add(log)
        db.session.commit()
        
        if request.is_json:
            return jsonify({
                'success': True,
                'message': 'Password changed successfully!'
            }), 200
        
        flash('Password changed successfully!', 'success')
        return redirect(url_for('dashboard.settings'))
        
    except ValueError as e:
        if request.is_json:
            return jsonify({'success': False, 'message': str(e)}), 400
        flash(str(e), 'error')
        return redirect(url_for('dashboard.settings'))
    except Exception as e:
        db.session.rollback()
        if request.is_json:
            return jsonify({'success': False, 'message': 'Failed to change password'}), 500
        flash('An error occurred. Please try again.', 'error')
        return redirect(url_for('dashboard.settings'))

@dashboard_bp.route('/settings/enable-2fa', methods=['POST'])
@login_required
def enable_2fa():
    """Enable two-factor authentication"""
    try:
        if current_user.two_factor_enabled:
            return jsonify({
                'success': False,
                'message': '2FA is already enabled'
            }), 400
        
        # Generate 2FA secret
        secret = current_user.enable_2fa()
        db.session.commit()
        
        # Generate QR code
        uri = current_user.get_2fa_uri()
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(uri)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        return jsonify({
            'success': True,
            'secret': secret,
            'qr_code': f'data:image/png;base64,{qr_code_base64}'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': 'Failed to enable 2FA'}), 500

@dashboard_bp.route('/settings/verify-2fa', methods=['POST'])
@login_required
def verify_and_enable_2fa():
    """Verify and confirm 2FA setup"""
    try:
        data = request.get_json() if request.is_json else request.form
        token = data.get('token', '').strip()
        
        if current_user.verify_2fa_token(token):
            # Log activity
            log = ActivityLog(
                user_id=current_user.id,
                action='2fa_enabled',
                description='User enabled 2FA',
                ip_address=request.remote_addr,
                user_agent=request.user_agent.string
            )
            db.session.add(log)
            db.session.commit()
            
            if request.is_json:
                return jsonify({
                    'success': True,
                    'message': '2FA enabled successfully!'
                }), 200
            
            flash('Two-factor authentication enabled successfully!', 'success')
            return redirect(url_for('dashboard.settings'))
        else:
            if request.is_json:
                return jsonify({
                    'success': False,
                    'message': 'Invalid verification code'
                }), 400
            flash('Invalid verification code', 'error')
            return redirect(url_for('dashboard.settings'))
            
    except Exception as e:
        if request.is_json:
            return jsonify({'success': False, 'message': 'Verification failed'}), 500
        flash('An error occurred. Please try again.', 'error')
        return redirect(url_for('dashboard.settings'))

@dashboard_bp.route('/settings/disable-2fa', methods=['POST'])
@login_required
def disable_2fa():
    """Disable two-factor authentication"""
    try:
        data = request.get_json() if request.is_json else request.form
        password = data.get('password', '')
        
        # Verify password
        if not current_user.check_password(password):
            raise ValueError('Incorrect password')
        
        # Disable 2FA
        current_user.disable_2fa()
        
        # Log activity
        log = ActivityLog(
            user_id=current_user.id,
            action='2fa_disabled',
            description='User disabled 2FA',
            ip_address=request.remote_addr,
            user_agent=request.user_agent.string
        )
        db.session.add(log)
        db.session.commit()
        
        if request.is_json:
            return jsonify({
                'success': True,
                'message': '2FA disabled successfully!'
            }), 200
        
        flash('Two-factor authentication disabled.', 'success')
        return redirect(url_for('dashboard.settings'))
        
    except ValueError as e:
        if request.is_json:
            return jsonify({'success': False, 'message': str(e)}), 400
        flash(str(e), 'error')
        return redirect(url_for('dashboard.settings'))
    except Exception as e:
        db.session.rollback()
        if request.is_json:
            return jsonify({'success': False, 'message': 'Failed to disable 2FA'}), 500
        flash('An error occurred. Please try again.', 'error')
        return redirect(url_for('dashboard.settings'))

@dashboard_bp.route('/api/stats')
@login_required
def api_stats():
    """API endpoint for dashboard statistics"""
    active_loans = [l for l in current_user.loans if l.status in ['active', 'approved']]
    
    stats = {
        'total_loans': current_user.loans.count(),
        'active_loans': len(active_loans),
        'total_borrowed': sum(loan.amount for loan in current_user.loans if loan.status != 'rejected'),
        'total_outstanding': sum(loan.outstanding_balance for loan in active_loans),
        'total_paid': sum(loan.paid_amount for loan in active_loans),
    }
    
    return jsonify(stats)
