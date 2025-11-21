#!/usr/bin/env python3
import os
from app import create_app, db
from app.models.models import User, Loan, Transaction, Notification, ActivityLog
from flask_migrate import Migrate

# Create the Flask application
app = create_app(os.getenv('FLASK_ENV', 'production'))
migrate = Migrate(app, db)

# Shell context for flask shell command
@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Loan': Loan,
        'Transaction': Transaction,
        'Notification': Notification,
        'ActivityLog': ActivityLog
    }

# Create database tables if they don't exist
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=app.config['DEBUG'])
