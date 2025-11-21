# BitCredit Africa - Crypto Loan Platform

A comprehensive Flask-based cryptocurrency loan platform with PostgreSQL database, featuring loan management, 2FA authentication, and an elegant dashboard.

## Features

- **User Authentication**: Secure registration, login with 2FA support
- **Loan Management**: Apply for loans, track repayments, view history
- **Dashboard Analytics**: Real-time charts and statistics
- **Transaction History**: Complete record of all financial activities
- **Withdrawal System**: Request withdrawals from available balance
- **Security**: Two-factor authentication, password management
- **Mobile Responsive**: Works seamlessly on all devices

## Technology Stack

- **Backend**: Flask 3.0, SQLAlchemy
- **Database**: PostgreSQL
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Authentication**: Flask-Login, PyOTP (for 2FA)
- **Security**: Flask-WTF (CSRF protection), Bcrypt

## Installation on Contabo VPS (62.171.129.174)

### 1. Prerequisites

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3 and pip
sudo apt install python3 python3-pip python3-venv -y

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib -y

# Install Nginx
sudo apt install nginx -y

# Install system dependencies
sudo apt install libpq-dev python3-dev -y
```

### 2. Database Setup

```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE bitcredit_db;
CREATE USER bitcredit_user WITH PASSWORD 'your_secure_password_here';
GRANT ALL PRIVILEGES ON DATABASE bitcredit_db TO bitcredit_user;
\q
```

### 3. Application Setup

```bash
# Create application directory
sudo mkdir -p /var/www/bitcredit
cd /var/www/bitcredit

# Extract your zip file here
# unzip bitcredit_app.zip

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
nano .env
```

Update `.env` with your configuration:
```
SECRET_KEY=your-super-secret-key-change-this
DATABASE_URL=postgresql://bitcredit_user:your_secure_password_here@localhost:5432/bitcredit_db
FLASK_ENV=production
DEBUG=False
```

### 4. Initialize Database

```bash
# Run migrations
source venv/bin/activate
export FLASK_APP=run.py
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# Or just let run.py create tables automatically
python3 run.py
```

### 5. Configure Gunicorn

Create `/etc/systemd/system/bitcredit.service`:

```ini
[Unit]
Description=BitCredit Africa Flask Application
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/bitcredit
Environment="PATH=/var/www/bitcredit/venv/bin"
Environment="FLASK_APP=run.py"
ExecStart=/var/www/bitcredit/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:5000 run:app

[Install]
WantedBy=multi-user.target
```

```bash
# Set proper permissions
sudo chown -R www-data:www-data /var/www/bitcredit

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable bitcredit
sudo systemctl start bitcredit
sudo systemctl status bitcredit
```

### 6. Configure Nginx

Create `/etc/nginx/sites-available/bitcredit`:

```nginx
server {
    listen 80;
    server_name 62.171.129.174 bitcreditafrica.com www.bitcreditafrica.com;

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

    client_max_body_size 10M;
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/bitcredit /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 7. SSL Certificate (Optional but Recommended)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Get certificate (replace with your domain)
sudo certbot --nginx -d bitcreditafrica.com -d www.bitcreditafrica.com
```

### 8. Firewall Configuration

```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

## Project Structure

```
bitcredit_app/
├── app/
│   ├── __init__.py              # Flask application factory
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py            # Database models
│   ├── controllers/
│   │   ├── main_controller.py   # Landing page routes
│   │   ├── auth_controller.py   # Authentication routes
│   │   ├── dashboard_controller.py  # Dashboard routes
│   │   └── error_handlers.py    # Error handling
│   ├── static/
│   │   ├── css/
│   │   │   ├── app.css          # Main styles
│   │   │   └── dashboard.css    # Dashboard styles
│   │   ├── js/
│   │   │   ├── app.js           # Main JavaScript
│   │   │   └── dashboard.js     # Dashboard JavaScript
│   │   └── images/              # Static images
│   └── templates/
│       ├── index.html           # Landing page
│       ├── auth/
│       │   ├── login.html
│       │   ├── register.html
│       │   └── verify_2fa.html
│       ├── dashboard/
│       │   ├── index.html       # Main dashboard
│       │   ├── apply_loan.html
│       │   ├── settings.html
│       │   └── ...
│       └── errors/
│           ├── 404.html
│           ├── 500.html
│           └── 403.html
├── config/
│   └── config.py                # Configuration
├── migrations/                   # Database migrations
├── run.py                       # Application entry point
├── requirements.txt             # Python dependencies
└── .env.example                 # Environment variables template
```

## Default Loan Configuration

- **Interest Rate**: 7% per annum
- **Max Loan Amount**: $112,500
- **Min Loan Amount**: $100
- **Collateral Ratio**: 150%
- **Supported Cryptocurrencies**: BTC, ETH, USDT, BNB, USDC

## Admin Tasks

### Create First User

```python
python3
>>> from app import create_app, db
>>> from app.models.models import User
>>> app = create_app()
>>> with app.app_context():
...     user = User(first_name='Admin', last_name='User', email='admin@bitcredit.com', phone='+234800000000', country='NG')
...     user.set_password('your_password_here')
...     db.session.add(user)
...     db.session.commit()
```

### View Logs

```bash
# Application logs
sudo journalctl -u bitcredit -f

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

### Restart Application

```bash
sudo systemctl restart bitcredit
sudo systemctl restart nginx
```

## Troubleshooting

### Database Connection Issues

```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check database connection
sudo -u postgres psql -d bitcredit_db
```

### Application Not Starting

```bash
# Check service status
sudo systemctl status bitcredit

# Check logs
sudo journalctl -u bitcredit -n 50
```

### Static Files Not Loading

```bash
# Check permissions
sudo chown -R www-data:www-data /var/www/bitcredit/app/static

# Check Nginx configuration
sudo nginx -t
```

## Security Notes

1. Change the `SECRET_KEY` in `.env` to a strong random string
2. Use strong database passwords
3. Enable SSL/TLS with Let's Encrypt
4. Keep system and dependencies updated
5. Enable 2FA for all admin accounts
6. Regularly backup the database
7. Monitor application logs for suspicious activity

## Backup & Maintenance

### Database Backup

```bash
# Create backup
sudo -u postgres pg_dump bitcredit_db > backup_$(date +%Y%m%d).sql

# Restore backup
sudo -u postgres psql bitcredit_db < backup_20240101.sql
```

### Update Application

```bash
cd /var/www/bitcredit
source venv/bin/activate
git pull  # or extract new zip
pip install -r requirements.txt
flask db upgrade
sudo systemctl restart bitcredit
```

## Support

For issues or questions:
- Email: support@bitcreditafrica.com
- Documentation: /help
- GitHub Issues: [Your Repository]

## License

Copyright © 2024 BitCredit Africa. All rights reserved.
