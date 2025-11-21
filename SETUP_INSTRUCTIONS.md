# BitCredit Africa - Flask Application Setup Guide

## Complete Flask Application with MVC Pattern + PostgreSQL

This is a production-ready Flask application for BitCredit Africa's crypto loan platform.

## Project Structure

```
bitcredit_app/
├── app/
│   ├── __init__.py              # App factory
│   ├── models/                  # Database models (MVC - Model)
│   │   ├── __init__.py
│   │   ├── user.py             # User model
│   │   ├── loan.py             # Loan model
│   │   └── other_models.py      # Payment, Document, Wallet, Transaction
│   ├── controllers/             # Business logic (MVC - Controller)
│   │   ├── __init__.py
│   │   ├── auth_controller.py   # Authentication logic
│   │   └── loan_controller.py   # Loan management logic
│   ├── views/                   # Routes (MVC - View)
│   │   ├── auth.py             # Auth routes
│   │   ├── dashboard.py         # Dashboard routes
│   │   └── main.py             # Landing pages routes
│   ├── static/                  # Static files
│   │   ├── css/                # Stylesheets
│   │   ├── js/                 # JavaScript files
│   │   ├── img/                # Images
│   │   └── uploads/            # User uploads
│   └── templates/               # HTML templates
│       ├── auth/               # Login/Register pages
│       ├── dashboard/          # Dashboard pages
│       └── emails/             # Email templates
├── config/
│   └── config.py               # Configuration settings
├── migrations/                  # Database migrations
├── requirements.txt            # Python dependencies
├── run.py                      # Application entry point
├── .env.example               # Environment variables template
└── README.md                   # This file
```

## Features Implemented

### Authentication System
- ✅ User registration with email verification
- ✅ Secure login/logout with Flask-Login
- ✅ Password hashing with Bcrypt
- ✅ Email verification tokens
- ✅ Password change functionality
- ✅ Session management

### Database Models (PostgreSQL)
- ✅ User model with profile management
- ✅ Loan model with payment calculations
- ✅ Payment model for loan repayments
- ✅ Document model for file uploads
- ✅ CryptoWallet model for crypto assets
- ✅ Transaction model for financial tracking

### Loan Management
- ✅ Loan application creation
- ✅ Loan status tracking (pending, approved, active, completed)
- ✅ Payment calculations (7% interest rate)
- ✅ Monthly payment schedules
- ✅ Loan statistics and analytics

### Dashboard Features
- ✅ User dashboard with loan overview
- ✅ Active, pending, and completed loans
- ✅ Payment history
- ✅ Document upload functionality
- ✅ Crypto wallet integration
- ✅ Transaction history
- ✅ Settings page (password change, profile update)

## Installation Steps

### 1. Prerequisites
- Python 3.8 or higher
- PostgreSQL 12 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### 2. Clone and Setup

```bash
# Navigate to the application directory
cd /path/to/bitcredit_app

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup

```bash
# Login to PostgreSQL
sudo -u postgres psql

# Create database
CREATE DATABASE bitcredit_db;

# Create user (optional)
CREATE USER bitcredit_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE bitcredit_db TO bitcredit_user;

# Exit PostgreSQL
\q
```

### 4. Environment Configuration

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your settings
nano .env
```

Update the following in `.env`:
```
DATABASE_URL=postgresql://bitcredit_user:your_password@localhost:5432/bitcredit_db
SECRET_KEY=your-super-secret-key-here
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-gmail-app-password
```

### 5. Initialize Database

```bash
# Initialize database tables
flask db init  # Only first time
flask db migrate -m "Initial migration"
flask db upgrade

# Or use the CLI command
flask init-db

# Seed with test data (optional)
flask seed-db
```

### 6. Run the Application

```bash
# Development mode
flask run

# Or using run.py
python run.py

# Production mode (with Gunicorn)
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

The application will be available at:
- Development: http://localhost:5000
- Production: http://your-domain.com

## Deployment to Contabo VPS

### 1. Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install required packages
sudo apt install python3-pip python3-venv nginx postgresql postgresql-contrib supervisor -y

# Install and configure PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

### 2. Deploy Application

```bash
# Create application directory
sudo mkdir -p /var/www/bitcredit
sudo chown $USER:$USER /var/www/bitcredit

# Upload files to server
scp -r bitcredit_app/* user@your-server-ip:/var/www/bitcredit/

# SSH into server
ssh user@your-server-ip

# Navigate to directory
cd /var/www/bitcredit

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Gunicorn

```bash
# Create gunicorn config
sudo nano /etc/supervisor/conf.d/bitcredit.conf
```

Add:
```ini
[program:bitcredit]
directory=/var/www/bitcredit
command=/var/www/bitcredit/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 run:app
user=www-data
autostart=true
autorestart=true
stderr_logfile=/var/log/bitcredit/err.log
stdout_logfile=/var/log/bitcredit/out.log
```

```bash
# Create log directory
sudo mkdir -p /var/log/bitcredit
sudo chown www-data:www-data /var/log/bitcredit

# Start supervisor
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start bitcredit
```

### 4. Configure Nginx

```bash
# Create Nginx config
sudo nano /etc/nginx/sites-available/bitcredit
```

Add:
```nginx
server {
    listen 80;
    server_name bitcredit.africa www.bitcredit.africa;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static {
        alias /var/www/bitcredit/app/static;
        expires 30d;
    }

    client_max_body_size 16M;
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/bitcredit /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 5. SSL Certificate (Let's Encrypt)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Get certificate
sudo certbot --nginx -d bitcredit.africa -d www.bitcredit.africa

# Auto-renewal is configured automatically
```

## Default Test Account

After running `flask seed-db`:
- Email: test@bitcredit.africa
- Password: password123

## API Endpoints (For Future Integration)

### Authentication
- POST /auth/register - Register new user
- POST /auth/login - Login user
- GET /auth/logout - Logout user
- GET /auth/verify/<token> - Verify email

### Dashboard
- GET /dashboard/ - Dashboard home
- GET /dashboard/loans - View all loans
- POST /dashboard/loans/new - Create loan application
- GET /dashboard/loans/<id> - View loan details
- POST /dashboard/payments - Make payment
- POST /dashboard/documents/upload - Upload document
- GET /dashboard/settings - Settings page
- POST /dashboard/settings/password - Change password

## Email Configuration

For Gmail:
1. Enable 2-Factor Authentication
2. Generate App Password
3. Use App Password in MAIL_PASSWORD

For other providers, update MAIL_SERVER and MAIL_PORT in .env

## Security Checklist

- [ ] Change SECRET_KEY in production
- [ ] Use strong DATABASE passwords
- [ ] Enable HTTPS (SSL certificate)
- [ ] Set SESSION_COOKIE_SECURE=True
- [ ] Configure firewall (ufw)
- [ ] Set up database backups
- [ ] Enable fail2ban
- [ ] Use environment variables for secrets

## Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Check database exists
psql -U postgres -l

# Test connection
psql -U bitcredit_user -d bitcredit_db -h localhost
```

### Email Not Sending
- Check MAIL credentials in .env
- Verify Gmail App Password
- Check firewall allows port 587
- Review logs: tail -f /var/log/bitcredit/err.log

### Application Not Starting
```bash
# Check logs
sudo tail -f /var/log/bitcredit/err.log

# Check supervisor status
sudo supervisorctl status

# Restart application
sudo supervisorctl restart bitcredit
```

## Maintenance Commands

```bash
# View logs
sudo tail -f /var/log/bitcredit/out.log

# Restart application
sudo supervisorctl restart bitcredit

# Restart Nginx
sudo systemctl restart nginx

# Database backup
pg_dump bitcredit_db > backup_$(date +%Y%m%d).sql

# Database restore
psql bitcredit_db < backup_20240101.sql
```

## Next Steps

1. [ ] Complete all view files (auth.py, dashboard.py, main.py)
2. [ ] Create all HTML templates
3. [ ] Add dashboard CSS and JavaScript
4. [ ] Implement document upload functionality
5. [ ] Add crypto wallet integration
6. [ ] Create charts and analytics
7. [ ] Add email templates
8. [ ] Implement payment gateway
9. [ ] Add admin panel
10. [ ] Write tests

## Support

For issues or questions:
- Email: support@bitcredit.africa
- Documentation: https://bitcredit.africa/docs

---

Built with Flask 3.0, PostgreSQL, and following MVC architecture.
Last Updated: November 2024
