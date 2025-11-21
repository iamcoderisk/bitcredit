from flask import flash, redirect, url_for, current_app
from flask_login import login_user, logout_user
from flask_mail import Message
from app import db, mail
from app.models import User
from datetime import datetime

class AuthController:
    """Controller for authentication operations"""
    
    @staticmethod
    def register_user(form_data):
        """Register a new user"""
        try:
            # Check if user already exists
            existing_user = User.query.filter_by(email=form_data['email']).first()
            if existing_user:
                return {'success': False, 'message': 'Email already registered'}
            
            # Create new user
            user = User(
                email=form_data['email'],
                first_name=form_data['first_name'],
                last_name=form_data['last_name'],
                phone=form_data.get('phone'),
                country=form_data.get('country')
            )
            user.set_password(form_data['password'])
            
            # Generate verification token
            token = user.generate_verification_token()
            
            db.session.add(user)
            db.session.commit()
            
            # Send verification email
            AuthController.send_verification_email(user, token)
            
            return {
                'success': True,
                'message': 'Account created successfully! Please check your email to verify your account.',
                'user': user
            }
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f'Registration error: {str(e)}')
            return {'success': False, 'message': 'An error occurred during registration'}
    
    @staticmethod
    def login_user_account(email, password, remember=False):
        """Authenticate and login user"""
        user = User.query.filter_by(email=email).first()
        
        if not user or not user.check_password(password):
            return {'success': False, 'message': 'Invalid email or password'}
        
        if not user.is_active:
            return {'success': False, 'message': 'Your account has been deactivated'}
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Login user
        login_user(user, remember=remember)
        
        return {
            'success': True,
            'message': 'Login successful',
            'user': user,
            'email_verified': user.email_verified
        }
    
    @staticmethod
    def logout_user_account():
        """Logout current user"""
        logout_user()
        return {'success': True, 'message': 'Logged out successfully'}
    
    @staticmethod
    def verify_email(token):
        """Verify user email with token"""
        user = User.query.filter_by(email_verification_token=token).first()
        
        if not user:
            return {'success': False, 'message': 'Invalid verification token'}
        
        user.verify_email()
        db.session.commit()
        
        return {'success': True, 'message': 'Email verified successfully', 'user': user}
    
    @staticmethod
    def send_verification_email(user, token):
        """Send email verification email"""
        try:
            verification_url = url_for('auth.verify_email', token=token, _external=True)
            
            msg = Message(
                subject='Verify Your BitCredit Africa Account',
                recipients=[user.email],
                html=f'''
                <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                    <div style="background: linear-gradient(135deg, #1a5aff 0%, #0d3db8 100%); padding: 30px; text-align: center;">
                        <h1 style="color: white; margin: 0;">BitCredit Africa</h1>
                    </div>
                    <div style="padding: 30px; background: #f8f9fc;">
                        <h2 style="color: #1a1f36;">Welcome, {user.first_name}!</h2>
                        <p style="color: #697386; line-height: 1.6;">
                            Thank you for registering with BitCredit Africa. Please verify your email address by clicking the button below:
                        </p>
                        <div style="text-align: center; margin: 30px 0;">
                            <a href="{verification_url}" 
                               style="background: linear-gradient(135deg, #1a5aff 0%, #0d3db8 100%); 
                                      color: white; padding: 15px 40px; text-decoration: none; 
                                      border-radius: 8px; display: inline-block; font-weight: bold;">
                                Verify Email Address
                            </a>
                        </div>
                        <p style="color: #697386; font-size: 14px;">
                            If the button doesn't work, copy and paste this link into your browser:<br>
                            <a href="{verification_url}" style="color: #1a5aff;">{verification_url}</a>
                        </p>
                        <p style="color: #697386; font-size: 14px;">
                            This link will expire in 24 hours.
                        </p>
                    </div>
                    <div style="padding: 20px; text-align: center; background: #0a1628; color: white;">
                        <p style="margin: 0; font-size: 14px;">© 2024 BitCredit Africa. All rights reserved.</p>
                    </div>
                </div>
                '''
            )
            
            mail.send(msg)
            return True
        except Exception as e:
            current_app.logger.error(f'Email sending error: {str(e)}')
            return False
    
    @staticmethod
    def resend_verification_email(email):
        """Resend verification email"""
        user = User.query.filter_by(email=email).first()
        
        if not user:
            return {'success': False, 'message': 'User not found'}
        
        if user.email_verified:
            return {'success': False, 'message': 'Email already verified'}
        
        token = user.generate_verification_token()
        db.session.commit()
        
        AuthController.send_verification_email(user, token)
        
        return {'success': True, 'message': 'Verification email sent'}
    
    @staticmethod
    def change_password(user, current_password, new_password):
        """Change user password"""
        if not user.check_password(current_password):
            return {'success': False, 'message': 'Current password is incorrect'}
        
        user.set_password(new_password)
        db.session.commit()
        
        return {'success': True, 'message': 'Password changed successfully'}
