# BitCredit Africa - VPS Deployment Guide
## Contabo VPS: 62.171.129.174

## QUICK DEPLOY (5 Minutes)

You're already logged in as root. Run these commands:

```bash
# 1. Upload the application
cd /var/www
# (Upload bitcredit_complete.zip here via SCP or download it)

# 2. Extract
unzip bitcredit_complete.zip
cd bitcredit_app

# 3. Run automated deployment
bash deploy_to_vps.sh
```

That's it! The script will:
- ✅ Install all dependencies
- ✅ Setup PostgreSQL database
- ✅ Configure Python environment
- ✅ Initialize database with tables
- ✅ Create test user
- ✅ Configure Nginx
- ✅ Setup Supervisor
- ✅ Configure firewall
- ✅ Start the application

## Access Your Application

**Immediately After Deployment:**
- http://62.171.129.174

**After DNS Setup:**
- http://bitcredit.africa

**Test Account:**
- Email: test@bitcredit.africa
- Password: password123

## Manual Deployment (If Needed)

### Step 1: Upload Files

```bash
# From your local machine
scp bitcredit_complete.zip root@62.171.129.174:/var/www/
```

### Step 2: Extract and Setup

```bash
# On VPS
cd /var/www
unzip bitcredit_complete.zip
cd bitcredit_app
```

### Step 3: Install System Dependencies

```bash
apt update && apt upgrade -y
apt install -y python3 python3-pip python3-venv postgresql postgresql-contrib nginx supervisor
```

### Step 4: Create Database

```bash
sudo -u postgres psql
```

In PostgreSQL:
```sql
CREATE DATABASE bitcredit_db;
CREATE USER bitcredit_user WITH PASSWORD 'BitCredit2024!Secure';
GRANT ALL PRIVILEGES ON DATABASE bitcredit_db TO bitcredit_user;
ALTER DATABASE bitcredit_db OWNER TO bitcredit_user;
\q
```

### Step 5: Setup Python Environment

```bash
cd /var/www/bitcredit_app
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 6: Configure Environment

```bash
cp .env.example .env
nano .env
```

Update these values:
```
DATABASE_URL=postgresql://bitcredit_user:BitCredit2024!Secure@localhost:5432/bitcredit_db
SECRET_KEY=<generate-a-random-key>
MAIL_PASSWORD=<your-gmail-app-password>
```

Generate secret key:
```bash
python3 -c 'import secrets; print(secrets.token_hex(32))'
```

### Step 7: Initialize Database

```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
flask seed-db
```

### Step 8: Configure Supervisor

Create: `/etc/supervisor/conf.d/bitcredit.conf`

```ini
[program:bitcredit]
directory=/var/www/bitcredit_app
command=/var/www/bitcredit_app/venv/bin/gunicorn -w 4 -b 127.0.0.1:5000 run:app
user=www-data
autostart=true
autorestart=true
stderr_logfile=/var/log/bitcredit/err.log
stdout_logfile=/var/log/bitcredit/out.log
environment=PATH="/var/www/bitcredit_app/venv/bin"
```

Start service:
```bash
mkdir -p /var/log/bitcredit
chown www-data:www-data /var/log/bitcredit
supervisorctl reread
supervisorctl update
supervisorctl start bitcredit
```

### Step 9: Configure Nginx

Create: `/etc/nginx/sites-available/bitcredit`

```nginx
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
        alias /var/www/bitcredit_app/app/static;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    client_max_body_size 16M;
}
```

Enable and start:
```bash
ln -s /etc/nginx/sites-available/bitcredit /etc/nginx/sites-enabled/
rm /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx
```

### Step 10: Configure Firewall

```bash
ufw allow 22
ufw allow 80
ufw allow 443
ufw enable
```

### Step 11: Set Permissions

```bash
chown -R www-data:www-data /var/www/bitcredit_app
chmod -R 755 /var/www/bitcredit_app
```

## SSL Certificate (HTTPS)

After your domain DNS points to 62.171.129.174:

```bash
apt install certbot python3-certbot-nginx -y
certbot --nginx -d bitcredit.africa -d www.bitcredit.africa
```

## DNS Configuration

Point your domain to your VPS:

**A Records:**
```
Type: A
Name: @
Value: 62.171.129.174
TTL: 3600

Type: A
Name: www
Value: 62.171.129.174
TTL: 3600
```

## Management Commands

### Check Application Status
```bash
supervisorctl status bitcredit
```

### View Logs
```bash
# Application logs
tail -f /var/log/bitcredit/out.log
tail -f /var/log/bitcredit/err.log

# Nginx logs
tail -f /var/log/nginx/bitcredit_access.log
tail -f /var/log/nginx/bitcredit_error.log
```

### Restart Application
```bash
supervisorctl restart bitcredit
```

### Restart Nginx
```bash
systemctl restart nginx
```

### Update Application
```bash
cd /var/www/bitcredit_app
git pull  # if using git
source venv/bin/activate
pip install -r requirements.txt
flask db migrate -m "Update"
flask db upgrade
supervisorctl restart bitcredit
```

## Troubleshooting

### Application Not Starting
```bash
# Check supervisor status
supervisorctl status bitcredit

# View error logs
tail -50 /var/log/bitcredit/err.log

# Check if port 5000 is in use
netstat -tulpn | grep 5000

# Restart
supervisorctl restart bitcredit
```

### Database Connection Error
```bash
# Check PostgreSQL is running
systemctl status postgresql

# Test connection
psql -U bitcredit_user -d bitcredit_db -h localhost

# Check credentials in .env file
cat /var/www/bitcredit_app/.env | grep DATABASE
```

### Nginx 502 Bad Gateway
```bash
# Check if Gunicorn is running
supervisorctl status bitcredit

# Check nginx error logs
tail -50 /var/log/nginx/bitcredit_error.log

# Restart both
supervisorctl restart bitcredit
systemctl restart nginx
```

### Static Files Not Loading
```bash
# Check permissions
ls -la /var/www/bitcredit_app/app/static

# Fix permissions
chown -R www-data:www-data /var/www/bitcredit_app/app/static
chmod -R 755 /var/www/bitcredit_app/app/static
```

## Email Configuration

To enable email verification:

1. **For Gmail:**
   - Enable 2-Factor Authentication
   - Generate App Password: https://myaccount.google.com/apppasswords
   - Update `.env`: `MAIL_PASSWORD=your-16-char-app-password`

2. **Restart application:**
   ```bash
   supervisorctl restart bitcredit
   ```

## Security Checklist

- [x] Firewall configured (UFW)
- [ ] SSL certificate installed (HTTPS)
- [ ] Strong database password set
- [ ] SECRET_KEY is random and secure
- [ ] Email credentials configured
- [ ] Regular backups scheduled
- [ ] fail2ban installed (recommended)
- [ ] Security updates enabled

## Backup Strategy

### Database Backup
```bash
# Create backup
pg_dump -U bitcredit_user bitcredit_db > /backups/bitcredit_$(date +%Y%m%d).sql

# Restore backup
psql -U bitcredit_user bitcredit_db < /backups/bitcredit_20241121.sql
```

### Full Application Backup
```bash
tar -czf /backups/bitcredit_app_$(date +%Y%m%d).tar.gz /var/www/bitcredit_app
```

### Automated Backups (Cron)
```bash
crontab -e
```

Add:
```
0 2 * * * pg_dump -U bitcredit_user bitcredit_db > /backups/bitcredit_$(date +\%Y\%m\%d).sql
0 3 * * * find /backups -name "bitcredit_*.sql" -mtime +7 -delete
```

## Performance Optimization

### Enable Gzip Compression
Add to nginx config:
```nginx
gzip on;
gzip_types text/plain text/css application/json application/javascript;
gzip_min_length 1000;
```

### Database Connection Pooling
Already configured in SQLAlchemy settings.

### Static File Caching
Already configured with 30-day expiry.

## Monitoring

### Install Monitoring Tools
```bash
apt install htop iotop nethogs -y
```

### Check Resources
```bash
# CPU and Memory
htop

# Disk usage
df -h

# Database size
sudo -u postgres psql -c "SELECT pg_size_pretty(pg_database_size('bitcredit_db'));"
```

## Support

**Documentation:** See COMPLETE_DEPLOYMENT.md in package

**Logs Location:**
- Application: /var/log/bitcredit/
- Nginx: /var/log/nginx/
- PostgreSQL: /var/log/postgresql/

**Common Commands:**
```bash
# Check all services
systemctl status postgresql nginx supervisor

# View running processes
ps aux | grep gunicorn

# Check disk space
df -h

# Check memory
free -h
```

---

**Server IP:** 62.171.129.174
**Test URL:** http://62.171.129.174
**Production URL:** https://bitcredit.africa (after DNS + SSL)

Your BitCredit Africa application is production-ready!
