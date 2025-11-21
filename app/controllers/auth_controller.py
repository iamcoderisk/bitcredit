from flask import Blueprint, render_template, redirect, url_for, flash, request, session, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app.models.models import User, ActivityLog
from app import db
from datetime import datetime
import qrcode
import io
import base64

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        try:
            data = request.get_json() if request.is_json else request.form
            
            # Validate input
            first_name = data.get('first_name', '').strip()
            last_name = data.get('last_name', '').strip()
            email = data.get('email', '').strip().lower()
            phone = data.get('phone', '').strip()
            country = data.get('country', '').strip()
            password = data.get('password', '')
            
            # Check if user already exists
            if User.query.filter_by(email=email).first():
                if request.is_json:
                    return jsonify({'success': False, 'message': 'Email already registered'}), 400
                flash('Email already registered. Please use a different email or sign in.', 'error')
                return redirect(url_for('auth.register'))
            
            # Create new user
            user = User(
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone=phone,
                country=country
            )
            user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            
            # Log registration
            log = ActivityLog(
                user_id=user.id,
                action='user_registered',
                description=f'New user registered: {email}',
                ip_address=request.remote_addr,
                user_agent=request.user_agent.string
            )
            db.session.add(log)
            db.session.commit()
            
            if request.is_json:
                return jsonify({
                    'success': True,
                    'message': 'Account created successfully!',
                    'redirect': url_for('auth.login')
                }), 201
            
            flash('Account created successfully! Please sign in.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            db.session.rollback()
            if request.is_json:
                return jsonify({'success': False, 'message': 'Registration failed'}), 500
            flash('An error occurred. Please try again.', 'error')
            return redirect(url_for('auth.register'))
    
    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    if request.method == 'POST':
        try:
            data = request.get_json() if request.is_json else request.form
            email = data.get('email', '').strip().lower()
            password = data.get('password', '')
            remember = data.get('remember', False)
            
            user = User.query.filter_by(email=email).first()
            
            if not user or not user.check_password(password):
                if request.is_json:
                    return jsonify({'success': False, 'message': 'Invalid email or password'}), 401
                flash('Invalid email or password', 'error')
                return redirect(url_for('auth.login'))
            
            if not user.is_active:
                if request.is_json:
                    return jsonify({'success': False, 'message': 'Account is inactive'}), 403
                flash('Your account has been deactivated. Please contact support.', 'error')
                return redirect(url_for('auth.login'))
            
            # Check if 2FA is enabled
            if user.two_factor_enabled:
                session['2fa_user_id'] = user.id
                session['remember_me'] = remember
                if request.is_json:
                    return jsonify({
                        'success': True,
                        'requires_2fa': True,
                        'redirect': url_for('auth.verify_2fa')
                    }), 200
                return redirect(url_for('auth.verify_2fa'))
            
            # Log the user in
            login_user(user, remember=remember)
            user.last_login = datetime.utcnow()
            
            # Log login
            log = ActivityLog(
                user_id=user.id,
                action='user_login',
                description=f'User logged in: {email}',
                ip_address=request.remote_addr,
                user_agent=request.user_agent.string
            )
            db.session.add(log)
            db.session.commit()
            
            next_page = request.args.get('next')
            if next_page:
                redirect_url = next_page
            else:
                redirect_url = url_for('dashboard.index')
            
            if request.is_json:
                return jsonify({
                    'success': True,
                    'message': 'Login successful',
                    'redirect': redirect_url
                }), 200
            
            flash(f'Welcome back, {user.first_name}!', 'success')
            return redirect(redirect_url)
            
        except Exception as e:
            if request.is_json:
                return jsonify({'success': False, 'message': 'Login failed'}), 500
            flash('An error occurred. Please try again.', 'error')
            return redirect(url_for('auth.login'))
    
    return render_template('auth/login.html')

@auth_bp.route('/verify-2fa', methods=['GET', 'POST'])
def verify_2fa():
    """Verify 2FA token"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    user_id = session.get('2fa_user_id')
    if not user_id:
        return redirect(url_for('auth.login'))
    
    user = User.query.get(user_id)
    if not user:
        session.pop('2fa_user_id', None)
        return redirect(url_for('auth.login'))
    
    if request.method == 'POST':
        try:
            data = request.get_json() if request.is_json else request.form
            token = data.get('token', '').strip()
            
            if user.verify_2fa_token(token):
                remember = session.get('remember_me', False)
                login_user(user, remember=remember)
                user.last_login = datetime.utcnow()
                
                # Log login
                log = ActivityLog(
                    user_id=user.id,
                    action='user_login_2fa',
                    description=f'User logged in with 2FA: {user.email}',
                    ip_address=request.remote_addr,
                    user_agent=request.user_agent.string
                )
                db.session.add(log)
                db.session.commit()
                
                # Clean up session
                session.pop('2fa_user_id', None)
                session.pop('remember_me', None)
                
                if request.is_json:
                    return jsonify({
                        'success': True,
                        'message': 'Login successful',
                        'redirect': url_for('dashboard.index')
                    }), 200
                
                flash(f'Welcome back, {user.first_name}!', 'success')
                return redirect(url_for('dashboard.index'))
            else:
                if request.is_json:
                    return jsonify({'success': False, 'message': 'Invalid verification code'}), 401
                flash('Invalid verification code', 'error')
                
        except Exception as e:
            if request.is_json:
                return jsonify({'success': False, 'message': 'Verification failed'}), 500
            flash('An error occurred. Please try again.', 'error')
    
    return render_template('auth/verify_2fa.html')

@auth_bp.route('/logout')
@login_required
def logout():
    """User logout"""
    # Log logout
    log = ActivityLog(
        user_id=current_user.id,
        action='user_logout',
        description=f'User logged out: {current_user.email}',
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string
    )
    db.session.add(log)
    db.session.commit()
    
    logout_user()
    flash('You have been logged out successfully.', 'success')
    return redirect(url_for('main.index'))
