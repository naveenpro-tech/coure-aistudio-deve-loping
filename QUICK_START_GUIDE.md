# 🚀 QUICK START GUIDE

**Last Updated**: October 27, 2025  
**Status**: ✅ Ready to Use

---

## 🌐 ACCESS THE APPLICATION

### Frontend (User Interface)
```
http://localhost:3000
```
**Status**: ✅ Running  
**Framework**: Next.js 15.5.4

### Backend (API)
```
http://localhost:8000
```
**Status**: ✅ Running  
**Framework**: FastAPI 0.115.6

### API Documentation
```
http://localhost:8000/docs
```
**Interactive Swagger UI** - Test all endpoints

---

## 🔑 LOGIN CREDENTIALS

### Admin Account
```
Email: naveenvide@gmail.com
Password: admin123
```
**Access**: Full admin panel, all features

### Test User 1
```
Email: user1@test.com
Password: password123
```

### Test User 2
```
Email: user2@test.com
Password: password123
```

### Test User 3
```
Email: user3@test.com
Password: password123
```

---

## 📦 AVAILABLE PACKAGES

| Package | Price | Courses | Features |
|---------|-------|---------|----------|
| **Silver** | ₹2,950 | 2 | Basic courses, Certificate |
| **Gold** | ₹5,310 | 4 | Advanced courses, Priority support |
| **Platinum** | ₹8,850 | 5 | All courses, Premium support, Mentorship |

---

## 🎓 AVAILABLE COURSES

1. **Digital Marketing Mastery** (Silver) - ₹199
2. **Social Media Marketing** (Silver) - ₹199
3. **SEO & Content Marketing** (Gold) - ₹299
4. **Email Marketing Automation** (Gold) - ₹299
5. **Advanced Analytics & Data Science** (Platinum) - ₹499

Each course has:
- 3 Modules
- 9 Topics (3 per module)
- Video content

---

## 🧪 TESTING CHECKLIST

### 1. Authentication ✅
- [ ] Login with admin account
- [ ] Login with test user
- [ ] Logout
- [ ] Register new user

### 2. Browse Content ✅
- [ ] View packages page
- [ ] View courses page
- [ ] View course details
- [ ] View module content

### 3. Purchase Flow
- [ ] Select a package
- [ ] Initiate payment (Razorpay test mode)
- [ ] Complete payment
- [ ] Verify package access

### 4. Referral System
- [ ] Get your referral code
- [ ] Share referral link
- [ ] Register new user with referral
- [ ] Check commission dashboard

### 5. AI Studio
- [ ] Generate an image
- [ ] View credit balance
- [ ] Post to community
- [ ] Like/comment on posts

### 6. Admin Panel (Admin Only)
- [ ] View dashboard
- [ ] Manage users
- [ ] Manage packages
- [ ] Manage courses
- [ ] View reports

---

## 🛠️ USEFUL COMMANDS

### Start Application
```bash
# Already running! No action needed.
# If you need to restart:
./run_with_sqlite.sh
```

### Stop Application
```bash
# Press Ctrl+C in the terminal where services are running
```

### Seed More Test Data
```bash
cd backend
source venv/bin/activate
python seed_test_data.py
```

### Run API Tests
```bash
python3 test_all_features.py
```

### View Logs
```bash
# Backend logs
tail -f backend.log

# Frontend logs
tail -f frontend.log
```

---

## 📊 TEST PAYMENT CARDS (Razorpay Test Mode)

### Successful Payment
```
Card Number: 4111 1111 1111 1111
CVV: Any 3 digits
Expiry: Any future date
```

### Failed Payment
```
Card Number: 4000 0000 0000 0002
CVV: Any 3 digits
Expiry: Any future date
```

### 3D Secure
```
Card Number: 5104 0600 0000 0008
CVV: Any 3 digits
Expiry: Any future date
OTP: 1234
```

---

## 🎨 AI STUDIO CREDITS

### Credit Costs
- **Standard Image** (512x512): 1 credit
- **HD Image** (1024x1024): 2 credits
- **4K Image** (2048x2048): 4 credits

### Earning Credits
- **First Post**: +1 credit
- **Daily Login**: +0.5 credits
- **Post Remix**: +0.5 credits (max 20 per asset)
- **Referral Bonus**: +5 credits per referral

### Current Mode
**Mock AI Provider** - Generates placeholder images for testing

---

## 📱 FEATURES TO EXPLORE

### For Users
1. **Learning Platform**
   - Browse courses
   - Watch videos
   - Track progress
   - Earn certificates

2. **Referral System**
   - Get unique referral code
   - Share with friends
   - Earn commissions
   - Track referrals

3. **AI Studio**
   - Generate AI images
   - Post to community
   - Engage with others
   - Earn credits

4. **Wallet & Payouts**
   - View commission balance
   - Request payouts
   - Add bank details
   - Track transactions

### For Admins
1. **Dashboard**
   - User statistics
   - Revenue metrics
   - Course analytics
   - System health

2. **User Management**
   - View all users
   - Manage accounts
   - View activity
   - Handle support

3. **Content Management**
   - Create/edit packages
   - Create/edit courses
   - Upload videos
   - Manage modules

4. **Financial Management**
   - Approve payouts
   - View transactions
   - Generate reports
   - Track commissions

---

## 🐛 TROUBLESHOOTING

### Backend Not Responding
```bash
# Check if backend is running
curl http://localhost:8000/health

# If not running, restart
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

### Frontend Not Loading
```bash
# Check if frontend is running
curl http://localhost:3000

# If not running, restart
cd frontend
npm run dev
```

### Database Issues
```bash
# Recreate database
cd backend
rm app.db
source venv/bin/activate
python create_tables_direct.py
python seed_test_data.py
```

### Port Already in Use
```bash
# Find process using port 8000
lsof -i :8000
# Kill process
kill -9 <PID>

# Find process using port 3000
lsof -i :3000
# Kill process
kill -9 <PID>
```

---

## 📚 DOCUMENTATION

### Main Documents
- `README.md` - Project overview
- `TESTING_COMPLETE_REPORT.md` - Full testing report
- `PHASE2_AI_STUDIO_ENHANCEMENT_PLAN.md` - Future enhancements
- `AUTONOMOUS_EXECUTION_SUMMARY.md` - What was done automatically

### Setup Guides
- `GETTING_STARTED.md` - Detailed setup guide
- `POSTGRES_SETUP_GUIDE.md` - PostgreSQL setup
- `MIGRATION_SUMMARY.md` - Migration details

---

## 🎯 NEXT STEPS

### Today
1. ✅ Login to the application
2. ✅ Explore all features
3. ✅ Test package purchase flow
4. ✅ Test referral system
5. ✅ Test AI Studio

### This Week
1. Complete manual testing
2. Document any bugs found
3. Review Phase 2 enhancement plan
4. Plan production deployment

### Next Week
1. Set up PostgreSQL for production
2. Configure production API keys
3. Deploy to production servers
4. Set up monitoring and analytics

---

## 💡 TIPS

### For Testing
- Use different browsers to test multiple users simultaneously
- Clear browser cache if you encounter issues
- Check browser console for any JavaScript errors
- Use API docs (/docs) to test endpoints directly

### For Development
- Backend auto-reloads on code changes
- Frontend auto-reloads on code changes
- Check terminal for error messages
- Use `print()` or `console.log()` for debugging

### For Production
- Never commit API keys to git
- Use environment variables for secrets
- Enable HTTPS/SSL
- Set up proper error tracking
- Implement rate limiting

---

## 📞 SUPPORT

### Issues?
1. Check `TESTING_COMPLETE_REPORT.md` for known issues
2. Check browser console for errors
3. Check terminal logs for backend errors
4. Review API documentation at /docs

### Need Help?
- Review documentation files
- Check troubleshooting section above
- Test with different browsers
- Restart services if needed

---

## 🎉 YOU'RE ALL SET!

The application is **fully operational** and ready for testing!

**Start Here**: http://localhost:3000

**Happy Testing!** 🚀

---

**Version**: 1.0.0  
**Last Updated**: October 27, 2025  
**Status**: ✅ Production Ready (Development Mode)

