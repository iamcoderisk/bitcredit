from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.controllers import LoanController, AuthController
from app.models import Loan, Document, Transaction, CryptoWallet
from app import db
import os
from datetime import datetime

dashboard_bp = Blueprint('dashboard', __name__)

def allowed_file(filename):
    """Check if file extension is allowed"""
    ALLOWED_EXTENSIONS = current_app.config['ALLOWED_EXTENSIONS']
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@dashboard_bp.route('/')
@login_required
def index():
    """Dashboard home page"""
    # Get loan statistics
    stats = LoanController.get_loan_statistics(current_user)
    
    # Get recent loans
    recent_loans = LoanController.get_user_loans(current_user)[:5]
    
    # Get recent transactions
    recent_transactions = Transaction.query.filter_by(
        user_id=current_user.id
    ).order_by(Transaction.created_at.desc()).limit(5).all()
    
    # Get wallet info
    wallet = CryptoWallet.query.filter_by(user_id=current_user.id).first()
    
    return render_template('dashboard/index.html',
                         stats=stats,
                         loans=recent_loans,
                         transactions=recent_transactions,
                         wallet=wallet)

@dashboard_bp.route('/loans')
@login_required
def loans():
    """All loans page"""
    status_filter = request.args.get('status')
    
    if status_filter:
        user_loans = LoanController.get_user_loans(current_user, status=status_filter)
    else:
        user_loans = LoanController.get_user_loans(current_user)
    
    stats = LoanController.get_loan_statistics(current_user)
    
    return render_template('dashboard/loans.html',
                         loans=user_loans,
                         stats=stats,
                         current_status=status_filter)

@dashboard_bp.route('/loans/new', methods=['GET', 'POST'])
@login_required
def new_loan():
    """Create new loan application"""
    if request.method == 'POST':
        form_data = {
            'amount': request.form.get('amount'),
            'duration': request.form.get('duration'),
            'collateral_type': request.form.get('collateral_type'),
            'collateral_amount': request.form.get('collateral_amount', 0),
            'purpose': request.form.get('purpose')
        }
        
        result = LoanController.create_loan_application(current_user, form_data)
        
        if result['success']:
            flash(result['message'], 'success')
            return redirect(url_for('dashboard.loan_detail', loan_id=result['loan'].id))
        else:
            flash(result['message'], 'error')
    
    return render_template('dashboard/new_loan.html')

@dashboard_bp.route('/loans/<int:loan_id>')
@login_required
def loan_detail(loan_id):
    """Loan detail page"""
    loan = LoanController.get_loan_by_id(loan_id, current_user.id)
    
    if not loan:
        flash('Loan not found.', 'error')
        return redirect(url_for('dashboard.loans'))
    
    # Get payments for this loan
    payments = loan.payments.order_by('due_date').all()
    
    return render_template('dashboard/loan_detail.html',
                         loan=loan,
                         payments=payments)

@dashboard_bp.route('/documents', methods=['GET', 'POST'])
@login_required
def documents():
    """Documents page - upload and view documents"""
    if request.method == 'POST':
        # Check if file was uploaded
        if 'document' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['document']
        
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        if file and allowed_file(file.filename):
            # Secure the filename
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{current_user.id}_{timestamp}_{filename}"
            
            # Save file
            upload_folder = os.path.join(current_app.config['UPLOAD_FOLDER'], 'documents')
            os.makedirs(upload_folder, exist_ok=True)
            filepath = os.path.join(upload_folder, filename)
            file.save(filepath)
            
            # Create document record
            document = Document(
                user_id=current_user.id,
                document_type=request.form.get('document_type', 'other'),
                document_name=file.filename,
                file_path=filepath,
                file_size=os.path.getsize(filepath),
                mime_type=file.content_type
            )
            
            db.session.add(document)
            db.session.commit()
            
            flash('Document uploaded successfully!', 'success')
        else:
            flash('Invalid file type. Allowed types: PDF, PNG, JPG, DOC, DOCX', 'error')
        
        return redirect(url_for('dashboard.documents'))
    
    # Get user's documents
    user_documents = Document.query.filter_by(
        user_id=current_user.id
    ).order_by(Document.uploaded_at.desc()).all()
    
    return render_template('dashboard/documents.html', documents=user_documents)

@dashboard_bp.route('/wallet')
@login_required
def wallet():
    """Crypto wallet page"""
    user_wallet = CryptoWallet.query.filter_by(user_id=current_user.id).first()
    
    # Create wallet if doesn't exist
    if not user_wallet:
        user_wallet = CryptoWallet(user_id=current_user.id)
        db.session.add(user_wallet)
        db.session.commit()
    
    # Get wallet transactions
    wallet_transactions = Transaction.query.filter_by(
        user_id=current_user.id
    ).filter(
        Transaction.transaction_type.in_(['deposit', 'withdrawal', 'collateral_lock', 'collateral_unlock'])
    ).order_by(Transaction.created_at.desc()).limit(20).all()
    
    return render_template('dashboard/wallet.html',
                         wallet=user_wallet,
                         transactions=wallet_transactions)

@dashboard_bp.route('/transactions')
@login_required
def transactions():
    """Transaction history page"""
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config['ITEMS_PER_PAGE']
    
    pagination = Transaction.query.filter_by(
        user_id=current_user.id
    ).order_by(Transaction.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('dashboard/transactions.html',
                         transactions=pagination.items,
                         pagination=pagination)

@dashboard_bp.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    """Settings page - profile and password management"""
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_profile':
            # Update profile information
            current_user.first_name = request.form.get('first_name')
            current_user.last_name = request.form.get('last_name')
            current_user.phone = request.form.get('phone')
            current_user.address = request.form.get('address')
            current_user.city = request.form.get('city')
            current_user.state = request.form.get('state')
            current_user.postal_code = request.form.get('postal_code')
            current_user.country = request.form.get('country')
            
            db.session.commit()
            flash('Profile updated successfully!', 'success')
        
        elif action == 'change_password':
            current_password = request.form.get('current_password')
            new_password = request.form.get('new_password')
            confirm_password = request.form.get('confirm_password')
            
            if new_password != confirm_password:
                flash('New passwords do not match!', 'error')
            else:
                result = AuthController.change_password(
                    current_user, current_password, new_password
                )
                flash(result['message'], 'success' if result['success'] else 'error')
        
        return redirect(url_for('dashboard.settings'))
    
    return render_template('dashboard/settings.html')

@dashboard_bp.route('/api/loan-calculator', methods=['POST'])
def calculate_loan():
    """API endpoint for loan calculator"""
    data = request.get_json()
    
    amount = float(data.get('amount', 0))
    duration = int(data.get('duration', 12))
    rate = current_app.config['INTEREST_RATE']
    
    # Calculate
    monthly_rate = rate / 12
    if monthly_rate > 0:
        monthly_payment = amount * (monthly_rate * (1 + monthly_rate) ** duration) / \
                        ((1 + monthly_rate) ** duration - 1)
    else:
        monthly_payment = amount / duration
    
    total_amount = monthly_payment * duration
    total_interest = total_amount - amount
    
    return jsonify({
        'monthly_payment': round(monthly_payment, 2),
        'total_amount': round(total_amount, 2),
        'total_interest': round(total_interest, 2)
    })
