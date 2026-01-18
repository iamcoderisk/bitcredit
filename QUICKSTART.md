# BitCredit Africa - Quick Start Guide

## Rapid Deployment on Contabo VPS (62.171.129.174)

### Option 1: Automated Deployment (Recommended)

1. **Upload the zip file to your VPS**
```bash
scp bitcredit_app.zip root@62.171.129.174:/root/
```

2. **SSH into your VPS**
```bash
ssh root@62.171.129.174
```

3. **Extract and run deployment script**
```bash
cd /root
unzip bitcredit_app.zip
cd bitcredit_app
chmod +x deploy.sh
./deploy.sh
```

4. **Follow the prompts:**
   - Enter database password (choose a strong password)
   - Enter admin email
   - Enter admin password

5. **Access your application**
   - Open browser: http://62.171.129.174
   - Login with admin credentials

**That's it! Your application is live! 🚀**

---

### Option 2: Manual Deployment

#### 1. Install Prerequisites
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install python3 python3-pip python3-venv postgresql postgresql-contrib nginx libpq-dev python3-dev -y
```

#### 2. Setup Database
```bash
sudo -u postgres psql
```
```sql
CREATE DATABASE bitcredit_db;
CREATE USER bitcredit_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE bitcredit_db TO bitcredit_user;
\q
```

#### 3. Deploy Application
```bash
sudo mkdir -p /var/www/bitcredit
cd /var/www/bitcredit
# Upload and extract your files here
unzip bitcredit_app.zip

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### 4. Configure Environment
```bash
cp .env.example .env
nano .env
```
Update these values:
- `SECRET_KEY` - Generate a random secret
- `DATABASE_URL` - Your PostgreSQL connection string

#### 5. Initialize Database
```bash
python3 run.py
# Wait for "Running on http://0.0.0.0:5000"
# Press Ctrl+C to stop
```

#### 6. Setup Gunicorn Service
```bash
sudo nano /etc/systemd/system/bitcredit.service
```
Paste the service configuration (see README.md)

```bash
sudo systemctl daemon-reload
sudo systemctl enable bitcredit
sudo systemctl start bitcredit
sudo systemctl status bitcredit
```

#### 7. Configure Nginx
```bash
sudo nano /etc/nginx/sites-available/bitcredit
```
Paste the Nginx configuration (see README.md)

```bash
sudo ln -s /etc/nginx/sites-available/bitcredit /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t
sudo systemctl restart nginx
```

#### 8. Configure Firewall
```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

---

## Post-Deployment

### Create Admin User
```python
python3
>>> from app import create_app, db
>>> from app.models.models import User
>>> app = create_app()
>>> with app.app_context():
...     admin = User(
...         first_name='Admin',
...         last_name='User',
...         email='admin@bitcredit.com',
...         phone='+234800000000',
...         country='NG'
...     )
...     admin.set_password('your_password')
...     db.session.add(admin)
...     db.session.commit()
>>> exit()
```

### Test the Application
1. Visit: http://62.171.129.174
2. Click "Sign In"
3. Login with admin credentials
4. Explore the dashboard!

---

## Troubleshooting

### Application won't start
```bash
sudo journalctl -u bitcredit -f
```

### Database connection issues
```bash
sudo -u postgres psql -d bitcredit_db
# Check if database exists
\l
# Check user permissions
\du
```

### Nginx errors
```bash
sudo nginx -t
sudo tail -f /var/log/nginx/error.log
```

### Reset everything and start over
```bash
sudo systemctl stop bitcredit
sudo systemctl stop nginx
sudo -u postgres psql -c "DROP DATABASE bitcredit_db;"
sudo -u postgres psql -c "DROP USER bitcredit_user;"
sudo rm -rf /var/www/bitcredit
# Now start from step 2
```

---

## Key URLs

- **Landing Page**: http://62.171.129.174/
- **Login**: http://62.171.129.174/auth/login
- **Register**: http://62.171.129.174/auth/register
- **Dashboard**: http://62.171.129.174/dashboard/

---

## Default Configuration

- **Interest Rate**: 7% per annum
- **Max Loan**: $112,500
- **Min Loan**: $100
- **Collateral**: 150% of loan amount
- **Supported Crypto**: BTC, ETH, USDT, BNB, USDC

---

## Important Files

- `/var/www/bitcredit/run.py` - Main application
- `/var/www/bitcredit/.env` - Configuration
- `/etc/systemd/system/bitcredit.service` - Service config
- `/etc/nginx/sites-available/bitcredit` - Nginx config
- `/var/log/bitcredit-error.log` - Application errors
- `/var/log/nginx/error.log` - Nginx errors

---

## Quick Commands

```bash
# Restart application
sudo systemctl restart bitcredit

# View logs
sudo journalctl -u bitcredit -f

# Check status
sudo systemctl status bitcredit
sudo systemctl status nginx

# Database backup
sudo -u postgres pg_dump bitcredit_db > backup_$(date +%Y%m%d).sql

# Update application
cd /var/www/bitcredit
source venv/bin/activate
git pull  # or upload new files
pip install -r requirements.txt
sudo systemctl restart bitcredit
```

---

## Support

For help, check:
- Full README.md for detailed documentation
- Application logs for error messages
- Test database connection manually

**Need help?** Create an issue or contact support.

---

## Security Checklist

- [ ] Changed SECRET_KEY in .env
- [ ] Used strong database password
- [ ] Enabled firewall
- [ ] Created admin account
- [ ] Tested login functionality
- [ ] Configured SSL (recommended)
- [ ] Set up backups
- [ ] Reviewed application logs

---

**Congratulations! Your BitCredit platform is now live! 🎉**
