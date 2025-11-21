# BitCredit Africa - Complete Deployment Guide

## 📦 What's Included

Your complete Flask application with:

✅ **Full MVC Architecture**
- Models: User, Loan, Transaction, Notification, ActivityLog
- Controllers: Main, Auth, Dashboard with all routes
- Views: 15+ responsive templates

✅ **Features**
- User authentication with 2FA support
- Loan application and management system  
- Real-time dashboard with Chart.js analytics
- Transaction history and tracking
- Withdrawal system
- Notification center
- Settings with password change and 2FA
- Mobile-responsive design
- PostgreSQL database integration

✅ **Security**
- CSRF protection
- Bcrypt password hashing
- Two-factor authentication (TOTP)
- Session management
- SQL injection prevention

---

## 🚀 Deployment to Contabo VPS (62.171.129.174)

### Step 1: Upload Files

**Option A: Using SCP (from your local machine)**
```bash
scp bitcredit_app.zip root@62.171.129.174:/root/
```

**Option B: Using SFTP**
1. Use FileZilla or WinSCP
2. Connect to 62.171.129.174
3. Upload bitcredit_app.zip

**Option C: Using wget (if file is hosted)**
```bash
ssh root@62.171.129.174
wget YOUR_FILE_URL/bitcredit_app.zip
```

### Step 2: Automated Deployment (Easiest!)

```bash
# SSH into your server
ssh root@62.171.129.174

# Extract files
unzip bitcredit_app.zip
cd bitcredit_app

# Run automated deployment
chmod +x deploy.sh
./deploy.sh
```

The script will:
1. ✓ Update system packages
2. ✓ Install Python, PostgreSQL, Nginx
3. ✓ Create and configure database
4. ✓ Setup virtual environment
5. ✓ Install Python dependencies
6. ✓ Create .env configuration
7. ✓ Initialize database tables
8. ✓ Configure Gunicorn service
9. ✓ Setup Nginx reverse proxy
10. ✓ Configure firewall
11. ✓ Create admin user

**Just follow the prompts!**

### Step 3: Verify Deployment

```bash
# Check application status
sudo systemctl status bitcredit

# Check Nginx status
sudo systemctl status nginx

# View application logs
sudo journalctl -u bitcredit -f
```

### Step 4: Access Your Application

Open browser:
- **Landing Page**: http://62.171.129.174
- **Login**: http://62.171.129.174/auth/login  
- **Dashboard**: http://62.171.129.174/dashboard

---

## 🎨 Dashboard Features

Your dashboard includes:

### Main Dashboard (/)
- **Real-time Statistics**
  - Available balance
  - Total borrowed
  - Outstanding balance  
  - Next payment due

- **Transaction Analytics Chart**
  - 6-month payment history
  - Visual withdrawal tracking
  - Interactive Chart.js graphs

- **Recent Activity Feed**
  - Latest transactions
  - Payment notifications
  - Status updates

- **Active Loans Display**
  - Loan cards with progress bars
  - Collateral information
  - Quick access buttons

### Loan Management
- **Apply for Loan** (/dashboard/loans/apply)
  - Amount selection ($100-$112,500)
  - Duration (3-36 months)
  - Collateral type (BTC, ETH, USDT, BNB, USDC)
  - Instant calculation
  
- **My Loans** (/dashboard/loans)
  - All loan history
  - Status indicators
  - Progress tracking
  - Detailed views

- **Loan Details** (/dashboard/loans/<id>)
  - Complete loan information
  - Collateral details
  - Payment schedule
  - Transaction history

### Financial Operations
- **Transactions** (/dashboard/transactions)
  - Complete history
  - Filterable table
  - Pagination support
  - Export capability

- **Withdrawal** (/dashboard/withdrawal)
  - Available balance display
  - Multiple currencies
  - Wallet/bank integration
  - Request tracking

### Account Management
- **Settings** (/dashboard/settings)
  - Change password
  - Enable/disable 2FA
  - QR code generation
  - Security options

- **Notifications** (/dashboard/notifications)
  - System alerts
  - Payment reminders
  - Loan updates
  - Read/unread status

---

## 🗄️ Database Structure

### Tables Created:
1. **users** - User accounts
2. **loans** - Loan applications
3. **transactions** - Financial records
4. **notifications** - User alerts
5. **activity_logs** - System audit trail

All relationships properly configured with foreign keys and cascading deletes.

---

## 🔧 Configuration

### Environment Variables (.env)

```env
# Change these values!
SECRET_KEY=your-super-secret-key-here
DATABASE_URL=postgresql://bitcredit_user:PASSWORD@localhost:5432/bitcredit_db

# Loan settings (can be customized)
DEFAULT_LOAN_INTEREST_RATE=7.0
MAX_LOAN_AMOUNT=112500
MIN_LOAN_AMOUNT=100
COLLATERAL_RATIO=150
```

### Default Settings

| Setting | Value |
|---------|-------|
| Interest Rate | 7% per annum |
| Max Loan | $112,500 |
| Min Loan | $100 |
| Collateral Required | 150% of loan |
| Session Timeout | 1 hour |
| Supported Crypto | BTC, ETH, USDT, BNB, USDC |

---

## 📱 Mobile Responsive

The dashboard is fully mobile-responsive with:
- Collapsible sidebar
- Touch-friendly buttons
- Optimized charts
- Responsive tables
- Mobile menu

---

## 🔐 Security Features

1. **Password Security**
   - Bcrypt hashing
   - Minimum 8 characters
   - Strength validation

2. **Two-Factor Authentication**
   - TOTP-based (Google Authenticator compatible)
   - QR code generation
   - Backup codes
   - Easy enable/disable

3. **Session Management**
   - Secure cookies
   - HTTP-only flags
   - CSRF protection
   - Session timeout

4. **Database Security**
   - Prepared statements
   - Input sanitization
   - SQL injection prevention

---

## 🧪 Testing Your Deployment

### 1. Test Landing Page
```bash
curl http://62.171.129.174/
# Should return HTML
```

### 2. Test Registration
1. Go to http://62.171.129.174/auth/register
2. Fill in the form
3. Submit
4. Check database:
```bash
sudo -u postgres psql -d bitcredit_db -c "SELECT email FROM users;"
```

### 3. Test Login
1. Go to http://62.171.129.174/auth/login
2. Login with registered user
3. Should redirect to dashboard

### 4. Test Loan Application
1. Login to dashboard
2. Click "Apply for Loan"
3. Fill form and submit
4. Check "My Loans" page

---

## 🔄 Maintenance

### Regular Backups
```bash
# Database backup
sudo -u postgres pg_dump bitcredit_db > backup_$(date +%Y%m%d).sql

# Restore from backup
sudo -u postgres psql bitcredit_db < backup_20241121.sql
```

### View Logs
```bash
# Application logs
sudo journalctl -u bitcredit -f

# Nginx access logs
sudo tail -f /var/log/nginx/access.log

# Nginx error logs
sudo tail -f /var/log/nginx/error.log

# Application error logs
sudo tail -f /var/log/bitcredit-error.log
```

### Restart Services
```bash
# Restart application
sudo systemctl restart bitcredit

# Restart Nginx
sudo systemctl restart nginx

# Restart PostgreSQL
sudo systemctl restart postgresql
```

### Update Application
```bash
cd /var/www/bitcredit
source venv/bin/activate

# Pull new changes or upload new files
# Then:
pip install -r requirements.txt
sudo systemctl restart bitcredit
```

---

## 🐛 Troubleshooting

### Application Won't Start
```bash
# Check service status
sudo systemctl status bitcredit

# Check for errors
sudo journalctl -u bitcredit -n 100

# Check if port is in use
sudo lsof -i :5000

# Restart service
sudo systemctl restart bitcredit
```

### Database Connection Failed
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test database connection
sudo -u postgres psql -d bitcredit_db

# Check DATABASE_URL in .env
cat /var/www/bitcredit/.env
```

### Static Files Not Loading
```bash
# Check permissions
sudo chown -R www-data:www-data /var/www/bitcredit/app/static

# Check Nginx config
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

### 502 Bad Gateway
```bash
# Application isn't running
sudo systemctl start bitcredit

# Check if Gunicorn is listening
sudo lsof -i :5000
```

---

## 🌐 Adding Domain Name

### 1. Point Domain to VPS
In your domain registrar:
```
A Record: @ -> 62.171.129.174
A Record: www -> 62.171.129.174
```

### 2. Update Nginx Config
```bash
sudo nano /etc/nginx/sites-available/bitcredit
```

Change:
```nginx
server_name 62.171.129.174;
```

To:
```nginx
server_name bitcreditafrica.com www.bitcreditafrica.com;
```

### 3. Get SSL Certificate
```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d bitcreditafrica.com -d www.bitcreditafrica.com
sudo systemctl restart nginx
```

---

## 📊 Performance Optimization

### 1. Enable Caching
Already configured in Nginx for static files (30-day cache)

### 2. Database Optimization
```sql
-- Add indexes for better performance
CREATE INDEX idx_loans_user_status ON loans(user_id, status);
CREATE INDEX idx_transactions_user ON transactions(user_id, created_at);
```

### 3. Increase Workers
Edit `/etc/systemd/system/bitcredit.service`:
```ini
ExecStart=/var/www/bitcredit/venv/bin/gunicorn --workers 8 --bind 127.0.0.1:5000 run:app
```

---

## 🎯 Next Steps

1. **Customize Branding**
   - Update logo colors
   - Add company information
   - Customize email templates

2. **Add Email Integration**
   - Configure SMTP in .env
   - Enable email notifications
   - Add verification emails

3. **Implement Payment Gateway**
   - Add crypto payment API
   - Integrate bank transfers
   - Setup webhooks

4. **Add Admin Panel**
   - Create admin routes
   - Add loan approval workflow
   - Add user management

5. **Setup Monitoring**
   - Add error tracking (Sentry)
   - Setup uptime monitoring
   - Configure alerts

---

## 📞 Support

### Documentation
- README.md - Full documentation
- QUICKSTART.md - Quick deployment guide
- This file - Comprehensive guide

### Need Help?
- Check application logs
- Review error messages
- Test database connection
- Verify file permissions

---

## ✅ Pre-Launch Checklist

- [ ] Application running (systemctl status bitcredit)
- [ ] Nginx running (systemctl status nginx)
- [ ] Database accessible (psql test)
- [ ] Landing page loads (http://62.171.129.174)
- [ ] Can register new user
- [ ] Can login successfully
- [ ] Dashboard displays correctly
- [ ] Can apply for loan
- [ ] Transactions page works
- [ ] Settings page functional
- [ ] 2FA can be enabled
- [ ] Mobile responsive
- [ ] Changed SECRET_KEY
- [ ] Strong database password
- [ ] Firewall configured
- [ ] SSL certificate (if using domain)
- [ ] Backup configured
- [ ] Logs rotating properly

---

## 🎉 Success!

Your BitCredit Africa platform is now fully deployed and ready to serve users!

**Access URLs:**
- Landing: http://62.171.129.174/
- Login: http://62.171.129.174/auth/login
- Dashboard: http://62.171.129.174/dashboard/

**Admin Commands:**
```bash
sudo systemctl status bitcredit  # Check status
sudo journalctl -u bitcredit -f  # View logs
sudo systemctl restart bitcredit # Restart app
```

**Happy lending! 🚀💰**
