# 🚀 Getting Started - Affiliate Learning Platform

## 🎯 What You Have Now

Your **Affiliate Learning Platform** is now fully configured with:

✅ **PostgreSQL Database** - Production-ready with Docker persistence  
✅ **Automated Migration** - One-command migration from SQLite  
✅ **Clean Project Structure** - Organized and professional  
✅ **Complete Documentation** - Setup guides and API docs  
✅ **Docker Deployment** - Full-stack containerization  
✅ **Connection Pooling** - Optimized for performance  

---

## ⚡ Quick Start (3 Options)

### Option 1: Automated Setup (Easiest) ⭐

```bash
# One command to set everything up
./setup_postgres.sh
```

This will:
1. ✅ Check prerequisites (Docker, Python, Node.js)
2. ✅ Start PostgreSQL container
3. ✅ Create environment file
4. ✅ Install all dependencies
5. ✅ Run database migrations
6. ✅ Create admin user
7. ✅ Start all services

**Time**: ~5 minutes

---

### Option 2: Docker Compose (Recommended for Development)

```bash
# 1. Create environment file
cp backend/.env.example backend/.env
# Edit backend/.env with your API keys

# 2. Start all services
docker-compose -f docker-compose.postgres.yml up -d

# 3. Check logs
docker-compose -f docker-compose.postgres.yml logs -f
```

**Time**: ~2 minutes

---

### Option 3: Manual Setup (Full Control)

```bash
# 1. Start PostgreSQL
docker-compose -f docker-compose.postgres.yml up -d postgres

# 2. Setup backend
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python create_admin_user.py

# 3. Setup frontend
cd ../frontend
npm install

# 4. Start services
# Terminal 1 (Backend):
cd backend && uvicorn app.main:app --reload

# Terminal 2 (Frontend):
cd frontend && npm run dev
```

**Time**: ~10 minutes

---

## 🌐 Access Your Application

After setup, access these URLs:

| Service | URL | Credentials |
|---------|-----|-------------|
| **Frontend** | http://localhost:3000 | Register new account |
| **Backend API** | http://localhost:8000 | - |
| **API Docs** | http://localhost:8000/docs | Interactive Swagger UI |
| **pgAdmin** | http://localhost:5050 | admin@affiliate.local / admin123 |

---

## 📋 Environment Variables Required

Edit `backend/.env` with these credentials:

### Database (Auto-configured for Docker)
```bash
DATABASE_URL=postgresql://affiliate_user:affiliate_secure_password_2024@localhost:5432/affiliate_db
```

### JWT Authentication
```bash
SECRET_KEY=your-super-secret-key-minimum-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
```

### Email (Hostinger SMTP)
```bash
SMTP_HOST=smtp.hostinger.com
SMTP_PORT=465
SMTP_USER=your-email@yourdomain.com
SMTP_PASSWORD=your-email-password
SMTP_FROM_EMAIL=noreply@yourdomain.com
SMTP_USE_TLS=true
```

### Razorpay (Payment Gateway)
```bash
RAZORPAY_KEY_ID=rzp_test_xxxxxxxxxxxxx
RAZORPAY_KEY_SECRET=xxxxxxxxxxxxxxxxxxxxx
```

### Cloudinary (Video/Image Storage)
```bash
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
```

### AI Services (Image Generation)
```bash
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxx
HUGGINGFACE_API_KEY=hf_xxxxxxxxxxxxxxxxxxxxx
GEMINI_API_KEY=xxxxxxxxxxxxxxxxxxxxx
```

---

## 🔄 Migrating from SQLite/LibSQL

If you have existing data in SQLite:

```bash
# 1. Start PostgreSQL
docker-compose -f docker-compose.postgres.yml up -d postgres

# 2. Run migration script
python migrate_to_postgres.py

# The script will:
# - Find your SQLite database
# - Create PostgreSQL tables
# - Migrate all data
# - Update sequences
# - Verify migration
# - Update .env file
```

---

## 🧪 Testing Your Setup

### 1. Check Services Status

```bash
docker-compose -f docker-compose.postgres.yml ps
```

Expected: All services "Up" and "healthy"

### 2. Test Database Connection

```bash
docker exec -it affiliate_postgres psql -U affiliate_user -d affiliate_db -c "\dt"
```

Expected: List of 24 tables

### 3. Test Backend API

```bash
curl http://localhost:8000/health
```

Expected: `{"status":"healthy"}`

### 4. Test Frontend

Open browser: http://localhost:3000

Expected: Homepage loads successfully

---

## 🛠️ Useful Commands

### Docker Management

```bash
# View logs
docker-compose -f docker-compose.postgres.yml logs -f

# View specific service logs
docker-compose -f docker-compose.postgres.yml logs -f backend

# Restart services
docker-compose -f docker-compose.postgres.yml restart

# Stop all services
docker-compose -f docker-compose.postgres.yml down

# Stop and remove volumes (⚠️ deletes data)
docker-compose -f docker-compose.postgres.yml down -v

# Rebuild containers
docker-compose -f docker-compose.postgres.yml up -d --build
```

### Database Management

```bash
# Access PostgreSQL shell
docker exec -it affiliate_postgres psql -U affiliate_user -d affiliate_db

# Inside psql:
\dt                    # List tables
\d users              # Describe users table
SELECT COUNT(*) FROM users;
\q                    # Quit

# Backup database
docker exec affiliate_postgres pg_dump -U affiliate_user affiliate_db > backup.sql

# Restore database
docker exec -i affiliate_postgres psql -U affiliate_user -d affiliate_db < backup.sql
```

### Backend Development

```bash
cd backend

# Activate virtual environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Run migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"

# Run backend
uvicorn app.main:app --reload

# Run tests
pytest
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Run production build
npm start

# Run tests
npm test
```

---

## 📚 Documentation

- **[POSTGRES_SETUP_GUIDE.md](POSTGRES_SETUP_GUIDE.md)** - Complete PostgreSQL setup and troubleshooting
- **[MIGRATION_SUMMARY.md](MIGRATION_SUMMARY.md)** - What changed and why
- **[README.md](README.md)** - Project overview and features
- **[API Docs](http://localhost:8000/docs)** - Interactive API documentation (when backend is running)

---

## 🐛 Troubleshooting

### PostgreSQL won't start

```bash
# Check if port 5432 is in use
lsof -i :5432  # Mac/Linux
netstat -ano | findstr :5432  # Windows

# Stop existing PostgreSQL
sudo systemctl stop postgresql  # Linux
brew services stop postgresql  # Mac

# Remove old volumes and restart
docker-compose -f docker-compose.postgres.yml down -v
docker-compose -f docker-compose.postgres.yml up -d postgres
```

### Backend won't start

```bash
# Check logs
docker-compose -f docker-compose.postgres.yml logs backend

# Common issues:
# 1. Missing .env file → cp backend/.env.example backend/.env
# 2. Database not ready → Wait 10 seconds and retry
# 3. Port 8000 in use → Change port in docker-compose.postgres.yml
```

### Frontend won't start

```bash
# Check logs
docker-compose -f docker-compose.postgres.yml logs frontend

# Common issues:
# 1. node_modules missing → cd frontend && npm install
# 2. Port 3000 in use → Change port in docker-compose.postgres.yml
# 3. Backend not accessible → Check NEXT_PUBLIC_API_URL in .env
```

### Migration fails

```bash
# Check SQLite database exists
ls -lh backend/app.db

# Check PostgreSQL is accessible
docker exec -it affiliate_postgres psql -U affiliate_user -d affiliate_db -c "SELECT version();"

# Run migration with verbose output
python migrate_to_postgres.py 2>&1 | tee migration.log
```

---

## 🚀 Next Steps

1. ✅ **Complete setup** using one of the three options above
2. ✅ **Test all services** using the testing commands
3. ✅ **Create admin account** and login
4. ✅ **Create packages** (Silver, Gold, Platinum)
5. ✅ **Create courses** with modules and topics
6. ✅ **Upload videos** to Cloudinary
7. ✅ **Test payment flow** with Razorpay test mode
8. ✅ **Test Studio feature** with AI image generation
9. ✅ **Test referral system** with multiple users
10. 🚀 **Deploy to production** (see deployment guide)

---

## 🎉 You're Ready!

Your Affiliate Learning Platform is now:
- ✅ Running on PostgreSQL with persistence
- ✅ Fully containerized with Docker
- ✅ Optimized with connection pooling
- ✅ Production-ready architecture
- ✅ Clean and organized codebase

**Start building your MLM empire!** 💰

---

**Need Help?** Check the documentation or review the troubleshooting section above.

**Ready to Deploy?** See `docs/deployment/` for production deployment guides.

