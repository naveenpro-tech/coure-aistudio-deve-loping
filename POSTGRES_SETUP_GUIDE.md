# 🐘 PostgreSQL Setup & Migration Guide

Complete guide for migrating from SQLite/LibSQL to PostgreSQL with Docker persistence.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start](#quick-start)
3. [Detailed Setup](#detailed-setup)
4. [Migration Process](#migration-process)
5. [Verification](#verification)
6. [Troubleshooting](#troubleshooting)
7. [Production Deployment](#production-deployment)

---

## 🔧 Prerequisites

### Required Software

- **Docker Desktop** (v20.10+)
- **Docker Compose** (v2.0+)
- **Python** (3.10+)
- **Node.js** (20+)

### Check Installations

```bash
docker --version
docker-compose --version
python --version
node --version
```

---

## 🚀 Quick Start

### Option 1: Fresh PostgreSQL Setup (No Migration)

```bash
# 1. Start PostgreSQL with Docker
docker-compose -f docker-compose.postgres.yml up -d postgres

# 2. Wait for PostgreSQL to be ready (10-15 seconds)
docker-compose -f docker-compose.postgres.yml logs -f postgres

# 3. Create .env file in backend/
cp backend/.env.example backend/.env

# 4. Update DATABASE_URL in backend/.env
DATABASE_URL=postgresql://affiliate_user:affiliate_secure_password_2024@localhost:5432/affiliate_db

# 5. Run migrations
cd backend
alembic upgrade head

# 6. Create admin user
python create_admin_user.py

# 7. Start backend
uvicorn app.main:app --reload

# 8. Start frontend (in new terminal)
cd frontend
npm install
npm run dev
```

### Option 2: Migrate from Existing SQLite

```bash
# 1. Start PostgreSQL
docker-compose -f docker-compose.postgres.yml up -d postgres

# 2. Run migration script
python migrate_to_postgres.py

# 3. Start services
docker-compose -f docker-compose.postgres.yml up -d
```

---

## 📖 Detailed Setup

### Step 1: Start PostgreSQL Container

```bash
# Start only PostgreSQL
docker-compose -f docker-compose.postgres.yml up -d postgres

# Check status
docker-compose -f docker-compose.postgres.yml ps

# View logs
docker-compose -f docker-compose.postgres.yml logs -f postgres
```

**Expected Output:**
```
✅ PostgreSQL started on port 5432
✅ Database 'affiliate_db' created
✅ User 'affiliate_user' created
```

### Step 2: Access pgAdmin (Optional)

pgAdmin is a web-based PostgreSQL management tool.

```bash
# Start pgAdmin
docker-compose -f docker-compose.postgres.yml up -d pgadmin

# Access at: http://localhost:5050
# Email: admin@affiliate.local
# Password: admin123
```

**Add Server in pgAdmin:**
1. Right-click "Servers" → "Register" → "Server"
2. **General Tab:**
   - Name: `Affiliate DB`
3. **Connection Tab:**
   - Host: `postgres` (or `localhost` if accessing from host)
   - Port: `5432`
   - Database: `affiliate_db`
   - Username: `affiliate_user`
   - Password: `affiliate_secure_password_2024`

### Step 3: Configure Backend

Create `backend/.env` file:

```bash
# Database
DATABASE_URL=postgresql://affiliate_user:affiliate_secure_password_2024@localhost:5432/affiliate_db

# JWT
SECRET_KEY=your-super-secret-key-min-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# Email (Hostinger SMTP)
EMAIL_FROM=noreply@yourdomain.com
SMTP_HOST=smtp.hostinger.com
SMTP_PORT=465
SMTP_USER=your-email@yourdomain.com
SMTP_PASSWORD=your-email-password
SMTP_FROM_EMAIL=noreply@yourdomain.com
SMTP_USE_TLS=true

# Razorpay
RAZORPAY_KEY_ID=your_razorpay_key_id
RAZORPAY_KEY_SECRET=your_razorpay_key_secret

# Cloudinary
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret

# AI Services
OPENAI_API_KEY=your_openai_key
HUGGINGFACE_API_KEY=your_huggingface_key
GEMINI_API_KEY=your_gemini_key

# Application
APP_NAME=Affiliate Learning Platform
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
ENVIRONMENT=development

# Payout
PAYOUT_DAY=MONDAY
MINIMUM_PAYOUT_AMOUNT=500.0

# Studio
IMAGEGEN_PROVIDER=auto
STORAGE_PROVIDER=cloudinary
```

### Step 4: Run Database Migrations

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Verify tables created
python -c "
from app.core.database import engine
from sqlalchemy import inspect
inspector = inspect(engine)
print('Tables:', inspector.get_table_names())
"
```

**Expected Output:**
```
Tables: ['users', 'packages', 'courses', 'modules', 'topics', 'videos', ...]
```

---

## 🔄 Migration Process

### Automatic Migration (Recommended)

```bash
# Run migration script
python migrate_to_postgres.py
```

**What it does:**
1. ✅ Finds your SQLite database
2. ✅ Tests PostgreSQL connection
3. ✅ Creates all tables in PostgreSQL
4. ✅ Migrates all data
5. ✅ Updates sequences
6. ✅ Verifies migration
7. ✅ Updates .env file

### Manual Migration

If automatic migration fails:

```bash
# 1. Export SQLite data
sqlite3 backend/app.db .dump > sqlite_dump.sql

# 2. Convert to PostgreSQL format (manual editing required)
# - Change AUTOINCREMENT to SERIAL
# - Change datetime to TIMESTAMP
# - Fix boolean values (0/1 to false/true)

# 3. Import to PostgreSQL
docker exec -i affiliate_postgres psql -U affiliate_user -d affiliate_db < postgres_dump.sql
```

---

## ✅ Verification

### Check Database Connection

```bash
# Test connection
docker exec -it affiliate_postgres psql -U affiliate_user -d affiliate_db

# Inside psql:
\dt                    # List tables
\d users              # Describe users table
SELECT COUNT(*) FROM users;
\q                    # Quit
```

### Check Data Migration

```bash
# Run verification script
python -c "
from backend.app.core.database import SessionLocal
from backend.app.models.user import User

db = SessionLocal()
user_count = db.query(User).count()
print(f'Users in database: {user_count}')
db.close()
"
```

### Test API Endpoints

```bash
# Start backend
cd backend
uvicorn app.main:app --reload

# In another terminal, test endpoints
curl http://localhost:8000/health
curl http://localhost:8000/api/packages
```

---

## 🐛 Troubleshooting

### PostgreSQL Won't Start

```bash
# Check if port 5432 is already in use
lsof -i :5432  # macOS/Linux
netstat -ano | findstr :5432  # Windows

# Stop existing PostgreSQL
sudo systemctl stop postgresql  # Linux
brew services stop postgresql  # macOS

# Remove old volumes and restart
docker-compose -f docker-compose.postgres.yml down -v
docker-compose -f docker-compose.postgres.yml up -d postgres
```

### Connection Refused

```bash
# Check PostgreSQL is running
docker-compose -f docker-compose.postgres.yml ps

# Check logs
docker-compose -f docker-compose.postgres.yml logs postgres

# Restart PostgreSQL
docker-compose -f docker-compose.postgres.yml restart postgres
```

### Migration Fails

```bash
# Check SQLite database exists
ls -lh backend/app.db

# Check PostgreSQL is accessible
docker exec -it affiliate_postgres psql -U affiliate_user -d affiliate_db -c "SELECT version();"

# Run migration with verbose output
python migrate_to_postgres.py 2>&1 | tee migration.log
```

### Alembic Migration Errors

```bash
# Reset alembic version
docker exec -it affiliate_postgres psql -U affiliate_user -d affiliate_db -c "DROP TABLE IF EXISTS alembic_version;"

# Run migrations again
cd backend
alembic upgrade head
```

---

## 🚀 Production Deployment

### Recommended Providers

1. **Neon** (https://neon.tech)
   - Free tier: 0.5 GB storage
   - Serverless PostgreSQL
   - Auto-scaling

2. **Supabase** (https://supabase.com)
   - Free tier: 500 MB storage
   - Built-in auth & storage
   - Real-time features

3. **Railway** (https://railway.app)
   - $5/month for PostgreSQL
   - Easy deployment
   - Auto-backups

### Production Configuration

```bash
# Update backend/.env for production
DATABASE_URL=postgresql://user:password@host:5432/dbname?sslmode=require
ENVIRONMENT=production
SECRET_KEY=<generate-strong-secret-key>

# Use environment variables in production
# Never commit .env to git
```

### Backup Strategy

```bash
# Automated daily backups
docker exec affiliate_postgres pg_dump -U affiliate_user affiliate_db > backup_$(date +%Y%m%d).sql

# Restore from backup
docker exec -i affiliate_postgres psql -U affiliate_user -d affiliate_db < backup_20241027.sql
```

---

## 📊 Performance Optimization

### Connection Pooling

Already configured in `backend/app/core/database.py`:
- Pool size: 10
- Max overflow: 20
- Pre-ping: Enabled

### Indexes

Run after migration:

```sql
-- Add indexes for better performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_referral_code ON users(referral_code);
CREATE INDEX idx_payments_user_id ON payments(user_id);
CREATE INDEX idx_commissions_user_id ON commissions(user_id);
CREATE INDEX idx_generated_images_user_id ON generated_images(user_id);
```

---

## 🔒 Security Best Practices

1. **Change default password** in `docker-compose.postgres.yml`
2. **Use strong SECRET_KEY** (32+ characters)
3. **Enable SSL** in production
4. **Restrict network access** (firewall rules)
5. **Regular backups** (automated daily)
6. **Monitor logs** for suspicious activity

---

## 📞 Support

If you encounter issues:

1. Check logs: `docker-compose -f docker-compose.postgres.yml logs`
2. Verify environment variables in `backend/.env`
3. Test database connection manually
4. Review migration script output

---

## ✨ Next Steps

After successful migration:

1. ✅ Test all API endpoints
2. ✅ Verify user authentication
3. ✅ Test payment flow
4. ✅ Test image generation
5. ✅ Run frontend tests
6. ✅ Deploy to production

---

**🎉 Congratulations! Your PostgreSQL setup is complete!**

