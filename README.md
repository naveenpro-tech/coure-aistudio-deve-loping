# 🎓 Affiliate Learning Platform

A modern **2-Level MLM (Multi-Level Marketing) Affiliate Learning Platform** that combines educational content delivery with a sophisticated commission-based referral system and an innovative AI-powered community studio.

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.6-009688?logo=fastapi)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-15.5.4-000000?logo=next.js)](https://nextjs.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?logo=postgresql)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker)](https://www.docker.com/)

---

## ✨ Key Features

### 🎯 MLM System
- **2-Level Referral Tracking** - Direct and indirect referral commission system
- **3x3x2 Commission Matrix** - Sophisticated commission calculation (40% Level 1, 10% Level 2)
- **Automated Payouts** - Weekly automated commission distribution
- **Real-time Analytics** - Track earnings, referrals, and team performance

### 📚 Learning Platform
- **Package-Based Access** - Silver (₹2,950), Gold (₹5,310), Platinum (₹8,850)
- **Video Courses** - Cloudinary-hosted video streaming with progress tracking
- **Structured Content** - Courses → Modules → Topics → Videos hierarchy
- **Certificates** - Automated certificate generation on course completion

### 🎨 AI Community Studio
- **AI Image Generation** - DALL-E 3, Gemini, HuggingFace integration
- **Credit Economy** - 1 credit = ₹5, tiered pricing (1-4 credits per generation)
- **Community Sharing** - Public gallery with likes, comments, and remixes
- **Reward System** - Earn credits through engagement (first post, daily login, remixes)

### 💳 Payment & Commerce
- **Razorpay Integration** - Secure payment processing
- **Automated Commissions** - Instant commission calculation on successful payments
- **Wallet System** - Track earnings and withdrawals
- **Bank Integration** - Direct bank account payouts

---

## 🚀 Quick Start

See **[POSTGRES_SETUP_GUIDE.md](POSTGRES_SETUP_GUIDE.md)** for complete setup instructions.

```bash
# 1. Start PostgreSQL
docker-compose -f docker-compose.postgres.yml up -d postgres

# 2. Configure environment
cp backend/.env.example backend/.env
# Edit backend/.env with your credentials

# 3. Run migrations
cd backend && alembic upgrade head

# 4. Start services
docker-compose -f docker-compose.postgres.yml up -d
```

Access at:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **pgAdmin**: http://localhost:5050

---

## 📖 Documentation

- **[PostgreSQL Setup Guide](POSTGRES_SETUP_GUIDE.md)** - Complete PostgreSQL migration and setup
- **[API Documentation](http://localhost:8000/docs)** - Interactive Swagger UI
- **[User Guide](docs/USER_GUIDE_STUDIO.md)** - Studio feature user guide
- **[Admin Guide](docs/ADMIN_STUDIO_GUIDE.md)** - Admin panel guide

---

## 📈 Current Status

- ✅ **Backend**: 100% Complete (80+ endpoints, 17 models)
- ✅ **Frontend**: 95% Complete (42 pages, 100+ components)
- ✅ **MLM System**: Fully functional with automated commissions
- ✅ **AI Studio**: Complete with multi-provider support
- ✅ **Payment Integration**: Razorpay test mode ready
- ✅ **Database**: PostgreSQL migration ready

**Overall**: 🎉 **Production Ready**

---

**Made with 💻 and ☕ | 2024**
