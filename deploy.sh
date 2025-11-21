#!/bin/bash

# BitCredit Africa Deployment Script
# For Contabo VPS: 62.171.129.174

echo "======================================"
echo "BitCredit Africa - Deployment Script"
echo "======================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}➜ $1${NC}"
}

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    print_error "Please do not run this script as root. Run as a regular user with sudo privileges."
    exit 1
fi

print_info "Starting deployment process..."
echo ""

# Step 1: Update system
print_info "Step 1: Updating system packages..."
sudo apt update && sudo apt upgrade -y
print_success "System updated"
echo ""

# Step 2: Install dependencies
print_info "Step 2: Installing dependencies..."
sudo apt install -y python3 python3-pip python3-venv postgresql postgresql-contrib nginx libpq-dev python3-dev
print_success "Dependencies installed"
echo ""

# Step 3: Setup PostgreSQL
print_info "Step 3: Setting up PostgreSQL database..."
echo "Please enter a secure password for the database user:"
read -s DB_PASSWORD

sudo -u postgres psql << EOF
CREATE DATABASE bitcredit_db;
CREATE USER bitcredit_user WITH PASSWORD '$DB_PASSWORD';
GRANT ALL PRIVILEGES ON DATABASE bitcredit_db TO bitcredit_user;
ALTER USER bitcredit_user CREATEDB;
\q
EOF

if [ $? -eq 0 ]; then
    print_success "Database created"
else
    print_error "Database setup failed"
    exit 1
fi
echo ""

# Step 4: Create application directory
print_info "Step 4: Setting up application directory..."
sudo mkdir -p /var/www/bitcredit
sudo cp -r . /var/www/bitcredit/
sudo chown -R $USER:$USER /var/www/bitcredit
cd /var/www/bitcredit
print_success "Application directory created"
echo ""

# Step 5: Create virtual environment
print_info "Step 5: Creating Python virtual environment..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
print_success "Virtual environment created and dependencies installed"
echo ""

# Step 6: Create .env file
print_info "Step 6: Creating environment configuration..."
SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")

cat > .env << EOL
# Flask Configuration
FLASK_APP=run.py
FLASK_ENV=production
SECRET_KEY=$SECRET_KEY
DEBUG=False

# Database Configuration
DATABASE_URL=postgresql://bitcredit_user:$DB_PASSWORD@localhost:5432/bitcredit_db

# Application Settings
APP_NAME=BitCredit Africa
APP_URL=http://62.171.129.174

# Security
SESSION_COOKIE_SECURE=False
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax
PERMANENT_SESSION_LIFETIME=3600

# Loan Configuration
DEFAULT_LOAN_INTEREST_RATE=7.0
MAX_LOAN_AMOUNT=112500
MIN_LOAN_AMOUNT=100
COLLATERAL_RATIO=150
EOL

print_success ".env file created"
echo ""

# Step 7: Initialize database
print_info "Step 7: Initializing database..."
export FLASK_APP=run.py
python3 run.py &
sleep 3
pkill -f run.py
print_success "Database initialized"
echo ""

# Step 8: Configure Gunicorn service
print_info "Step 8: Configuring Gunicorn service..."
sudo tee /etc/systemd/system/bitcredit.service > /dev/null << EOF
[Unit]
Description=BitCredit Africa Flask Application
After=network.target

[Service]
User=$USER
Group=$USER
WorkingDirectory=/var/www/bitcredit
Environment="PATH=/var/www/bitcredit/venv/bin"
Environment="FLASK_APP=run.py"
ExecStart=/var/www/bitcredit/venv/bin/gunicorn --workers 4 --bind 127.0.0.1:5000 run:app --access-logfile /var/log/bitcredit-access.log --error-logfile /var/log/bitcredit-error.log

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable bitcredit
sudo systemctl start bitcredit

if [ $? -eq 0 ]; then
    print_success "Gunicorn service configured and started"
else
    print_error "Failed to start Gunicorn service"
    exit 1
fi
echo ""

# Step 9: Configure Nginx
print_info "Step 9: Configuring Nginx..."
sudo tee /etc/nginx/sites-available/bitcredit > /dev/null << 'EOF'
server {
    listen 80;
    server_name 62.171.129.174;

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
        add_header Cache-Control "public, immutable";
    }

    client_max_body_size 10M;
}
EOF

sudo ln -sf /etc/nginx/sites-available/bitcredit /etc/nginx/sites-enabled/
sudo rm -f /etc/nginx/sites-enabled/default
sudo nginx -t

if [ $? -eq 0 ]; then
    sudo systemctl restart nginx
    print_success "Nginx configured and restarted"
else
    print_error "Nginx configuration test failed"
    exit 1
fi
echo ""

# Step 10: Configure firewall
print_info "Step 10: Configuring firewall..."
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
echo "y" | sudo ufw enable
print_success "Firewall configured"
echo ""

# Step 11: Create admin user
print_info "Step 11: Creating admin user..."
echo "Enter admin email:"
read ADMIN_EMAIL
echo "Enter admin password:"
read -s ADMIN_PASSWORD

python3 << PYEOF
from app import create_app, db
from app.models.models import User

app = create_app()
with app.app_context():
    admin = User(
        first_name='Admin',
        last_name='User',
        email='$ADMIN_EMAIL',
        phone='+234800000000',
        country='NG',
        is_verified=True
    )
    admin.set_password('$ADMIN_PASSWORD')
    db.session.add(admin)
    db.session.commit()
    print('Admin user created successfully!')
PYEOF

print_success "Admin user created"
echo ""

# Final summary
echo ""
echo "======================================"
echo "Deployment Complete! 🎉"
echo "======================================"
echo ""
echo -e "${GREEN}Your BitCredit application is now running!${NC}"
echo ""
echo "Access your application at:"
echo -e "${YELLOW}http://62.171.129.174${NC}"
echo ""
echo "Admin credentials:"
echo "Email: $ADMIN_EMAIL"
echo "Password: [hidden]"
echo ""
echo "Useful commands:"
echo "  sudo systemctl status bitcredit  - Check application status"
echo "  sudo systemctl restart bitcredit - Restart application"
echo "  sudo systemctl restart nginx     - Restart Nginx"
echo "  sudo journalctl -u bitcredit -f  - View application logs"
echo ""
echo "Database backup:"
echo "  sudo -u postgres pg_dump bitcredit_db > backup.sql"
echo ""
print_success "Deployment completed successfully!"
