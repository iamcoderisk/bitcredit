from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.urls import url_parse
from app.controllers import AuthController
from app.models import User
from app import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        # Get form data
        form_data = {
            'email': request.form.get('email'),
            'password': request.form.get('password'),
            'first_name': request.form.get('first_name'),
            'last_name': request.form.get('last_name'),
            'phone': request.form.get('phone'),
            'country': request.form.get('country')
        }
        
        # Validate passwords match
        confirm_password = request.form.get('confirm_password')
        if form_data['password'] != confirm_password:
            flash('Passwords do not match!', 'error')
            return render_template('auth/signup.html')
        
        # Register user
        result = AuthController.register_user(form_data)
        
        if result['success']:
            flash(result['message'], 'success')
            return redirect(url_for('auth.login'))
        else:
            flash(result['message'], 'error')
    
    return render_template('auth/signup.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = request.form.get('remember', False)
        
        # Attempt login
        result = AuthController.login_user_account(email, password, remember)
        
        if result['success']:
            flash(result['message'], 'success')
            
            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            if not next_page or url_parse(next_page).netloc != '':
                next_page = url_for('dashboard.index')
            
            # Check if email is verified
            if not result['email_verified']:
                flash('Please verify your email address to access all features.', 'warning')
            
            return redirect(next_page)
        else:
            flash(result['message'], 'error')
    
    return render_template('auth/signin.html')

@auth_bp.route('/logout')
@login_required
def logout():
    """Logout user"""
    AuthController.logout_user_account()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('main.index'))

@auth_bp.route('/verify/<token>')
def verify_email(token):
    """Verify user email with token"""
    if current_user.is_authenticated and current_user.email_verified:
        flash('Your email is already verified.', 'info')
        return redirect(url_for('dashboard.index'))
    
    result = AuthController.verify_email(token)
    
    if result['success']:
        flash(result['message'], 'success')
        
        # Auto-login the user after verification
        if result.get('user'):
            login_user(result['user'])
            return redirect(url_for('dashboard.index'))
    else:
        flash(result['message'], 'error')
    
    return redirect(url_for('auth.login'))

@auth_bp.route('/resend-verification', methods=['POST'])
def resend_verification():
    """Resend verification email"""
    email = request.form.get('email')
    
    if not email:
        flash('Please provide your email address.', 'error')
        return redirect(url_for('auth.login'))
    
    result = AuthController.resend_verification_email(email)
    flash(result['message'], 'success' if result['success'] else 'error')
    
    return redirect(url_for('auth.login'))
