#!/bin/bash
# BitCredit Africa - Automated VPS Deployment Script
# Run this on your VPS: bash deploy_to_vps.sh

set -e

echo "════════════════════════════════════════════════════════════"
echo "  BitCredit Africa - Automated VPS Deployment"
echo "  Target: 62.171.129.174"
echo "════════════════════════════════════════════════════════════"
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}Step 1: Updating System...${NC}"
apt update && apt upgrade -y

echo -e "${YELLOW}Step 2: Installing Required Packages...${NC}"
apt install -y python3 python3-pip python3-venv postgresql postgresql-contrib nginx supervisor git

echo -e "${YELLOW}Step 3: Setting up PostgreSQL...${NC}"
sudo -u postgres psql << EOF
CREATE DATABASE bitcredit_db;
CREATE USER bitcredit_user WITH PASSWORD 'BitCredit2024!Secure';
GRANT ALL PRIVILEGES ON DATABASE bitcredit_db TO bitcredit_user;
ALTER DATABASE bitcredit_db OWNER TO bitcredit_user;
\q
EOF

echo -e "${GREEN}✓ PostgreSQL database created${NC}"

echo -e "${YELLOW}Step 4: Creating Application Directory...${NC}"
mkdir -p /var/www/bitcredit
cd /var/www/bitcredit

echo -e "${YELLOW}Step 5: Setting up Python Virtual Environment...${NC}"
python3 -m venv venv
source venv/bin/activate

echo -e "${YELLOW}Step 6: Installing Python Dependencies...${NC}"
pip install --upgrade pip
pip install -r requirements.txt

echo -e "${YELLOW}Step 7: Creating Environment File...${NC}"
cat > .env << 'ENVEOF'
FLASK_APP=run.py
FLASK_ENV=production
SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
DATABASE_URL=postgresql://bitcredit_user:BitCredit2024!Secure@localhost:5432/bitcredit_db
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=support@bitcredit.africa
MAIL_PASSWORD=your-gmail-app-password
MAIL_DEFAULT_SENDER=noreply@bitcredit.africa
APP_NAME=BitCredit Africa
DOMAIN=bitcredit.africa
UPLOAD_FOLDER=app/static/uploads
MAX_CONTENT_LENGTH=16777216
SESSION_COOKIE_SECURE=True
SESSION_COOKIE_HTTPONLY=True
SESSION_COOKIE_SAMESITE=Lax
REMEMBER_COOKIE_DURATION=2592000
ITEMS_PER_PAGE=10
ENVEOF

echo -e "${GREEN}✓ Environment file created${NC}"

echo -e "${YELLOW}Step 8: Initializing Database...${NC}"
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
flask seed-db

echo -e "${GREEN}✓ Database initialized${NC}"

echo -e "${YELLOW}Step 9: Setting Permissions...${NC}"
chown -R www-data:www-data /var/www/bitcredit
chmod -R 755 /var/www/bitcredit

echo -e "${YELLOW}Step 10: Configuring Supervisor...${NC}"
cat > /etc/supervisor/conf.d/bitcredit.conf << 'SUPEOF'
[program:bitcredit]
directory=/var/www/bitcredit
command=/var/www/bitcredit/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 run:app
user=www-data
autostart=true
autorestart=true
stderr_logfile=/var/log/bitcredit/err.log
stdout_logfile=/var/log/bitcredit/out.log
environment=PATH="/var/www/bitcredit/venv/bin"
SUPEOF

mkdir -p /var/log/bitcredit
chown www-data:www-data /var/log/bitcredit

supervisorctl reread
supervisorctl update
supervisorctl start bitcredit

echo -e "${GREEN}✓ Supervisor configured${NC}"

echo -e "${YELLOW}Step 11: Configuring Nginx...${NC}"
cat > /etc/nginx/sites-available/bitcredit << 'NGINXEOF'
server {
    listen 80;
    server_name bitcredit.africa www.bitcredit.africa 62.171.129.174;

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

    client_max_body_size 16M;

    access_log /var/log/nginx/bitcredit_access.log;
    error_log /var/log/nginx/bitcredit_error.log;
}
NGINXEOF

ln -sf /etc/nginx/sites-available/bitcredit /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

nginx -t && systemctl restart nginx

echo -e "${GREEN}✓ Nginx configured${NC}"

echo -e "${YELLOW}Step 12: Configuring Firewall...${NC}"
ufw allow 22
ufw allow 80
ufw allow 443
ufw --force enable

echo -e "${GREEN}✓ Firewall configured${NC}"

echo ""
echo "════════════════════════════════════════════════════════════"
echo -e "${GREEN}  ✓ DEPLOYMENT COMPLETE!${NC}"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "Your application is now running at:"
echo "  → http://62.171.129.174"
echo "  → http://bitcredit.africa (if DNS is configured)"
echo ""
echo "Test Account:"
echo "  Email: test@bitcredit.africa"
echo "  Password: password123"
echo ""
echo "Check application status:"
echo "  sudo supervisorctl status bitcredit"
echo ""
echo "View logs:"
echo "  sudo tail -f /var/log/bitcredit/err.log"
echo "  sudo tail -f /var/log/nginx/bitcredit_error.log"
echo ""
echo "Next steps:"
echo "  1. Configure your domain DNS to point to 62.171.129.174"
echo "  2. Install SSL certificate: sudo certbot --nginx -d bitcredit.africa"
echo "  3. Update MAIL_PASSWORD in /var/www/bitcredit/.env"
echo ""
