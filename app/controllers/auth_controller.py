from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from app import db
from app.models.models import User
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    print(f"Login route accessed. Method: {request.method}")
    print(f"Current session: {dict(session)}")
    
    # Check if already logged in
    if 'user_id' in session:
        print(f"User already logged in: {session.get('user_email')}")
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        print(f"Login attempt: {email}")
        
        if not email or not password:
            flash('Email and password are required', 'error')
            return render_template('auth/login.html')
        
        user = User.query.filter_by(email=email).first()
        
        if not user:
            print(f"User not found: {email}")
            flash('Invalid email or password', 'error')
            return render_template('auth/login.html')
        
        if not user.check_password(password):
            print(f"Wrong password for: {email}")
            flash('Invalid email or password', 'error')
            return render_template('auth/login.html')
        
        # Clear any existing session
        session.clear()
        
        # Set new session
        session['user_id'] = user.id
        session['user_email'] = user.email
        session['user_name'] = f"{user.first_name} {user.last_name}"
        session.permanent = True
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        print(f"✓ Login successful for {email}")
        print(f"✓ Session after login: {dict(session)}")
        
        flash('Login successful! Welcome back.', 'success')
        return redirect(url_for('dashboard.index'))
    
    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('main.index'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        try:
            first_name = request.form.get('first_name', '').strip()
            last_name = request.form.get('last_name', '').strip()
            email = request.form.get('email', '').strip().lower()
            phone = request.form.get('phone', '').strip()
            country = request.form.get('country', 'NG')
            password = request.form.get('password', '')
            
            if not all([first_name, last_name, email, password]):
                flash('All fields are required', 'error')
                return render_template('auth/register.html')
            
            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                flash('Email already registered. Please login.', 'error')
                return render_template('auth/register.html')
            
            new_user = User(
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone=phone,
                country=country
            )
            new_user.set_password(password)
            
            db.session.add(new_user)
            db.session.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            print(f"Registration error: {e}")
            flash('Registration failed. Please try again.', 'error')
            return render_template('auth/register.html')
    
    return render_template('auth/register.html')

@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email')
        flash('Password reset instructions sent to your email.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/forgot_password.html')
