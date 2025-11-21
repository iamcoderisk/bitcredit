from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import current_user
from app import db, mail
from flask_mail import Message

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Landing page"""
    # If user is logged in, redirect to dashboard
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))
    
    return render_template('index.html')

@main_bp.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        try:
            # Send email to support
            msg = Message(
                subject=f'Contact Form: {subject}',
                recipients=['support@bitcredit.africa'],
                html=f'''
                <h2>New Contact Form Submission</h2>
                <p><strong>Name:</strong> {name}</p>
                <p><strong>Email:</strong> {email}</p>
                <p><strong>Subject:</strong> {subject}</p>
                <p><strong>Message:</strong></p>
                <p>{message}</p>
                '''
            )
            mail.send(msg)
            flash('Thank you for your message! We will get back to you within 24 hours.', 'success')
        except Exception as e:
            flash('There was an error sending your message. Please try again later.', 'error')
        
        return redirect(url_for('main.contact'))
    
    return render_template('contact.html')

@main_bp.route('/faq')
def faq():
    """FAQ page"""
    return render_template('faq.html')

@main_bp.route('/help')
def help():
    """Help page"""
    return render_template('help.html')
