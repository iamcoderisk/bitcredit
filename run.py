import os
from app import create_app, db
from app.models import User, Loan, Payment, Document, CryptoWallet, Transaction
from flask_migrate import upgrade

# Create Flask application
app = create_app(os.getenv('FLASK_ENV') or 'development')

# Shell context for flask shell
@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Loan': Loan,
        'Payment': Payment,
        'Document': Document,
        'CryptoWallet': CryptoWallet,
        'Transaction': Transaction
    }

# CLI commands
@app.cli.command()
def init_db():
    """Initialize the database."""
    db.create_all()
    print('Database initialized!')

@app.cli.command()
def seed_db():
    """Seed the database with sample data."""
    # Create a test user
    if not User.query.filter_by(email='test@bitcredit.africa').first():
        user = User(
            email='test@bitcredit.africa',
            first_name='Test',
            last_name='User',
            phone='+234 800 000 0000',
            country='NG',
            email_verified=True
        )
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        print('Test user created: test@bitcredit.africa / password123')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
