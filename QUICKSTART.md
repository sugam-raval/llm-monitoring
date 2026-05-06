# LLM Monitoring System - Quick Start Guide

## ⚡ Quick Setup (5 minutes)

### Step 1: Configure Database

```bash
# Copy environment template
cp .env.example .env

# Edit with your database credentials
nano .env  # or use your preferred editor
```

Update these values in `.env`:
```env
# UAT Database
UAT_DB_HOST=your-uat-host
UAT_DB_DATABASE=llm_monitoring_uat
UAT_DB_USER=your-username
UAT_DB_PASSWORD=your-password

# Staging & Production (similar pattern)
...
```

### Step 2: Install Prerequisites

**Backend (Python with UV):**
```bash
# Install UV package manager (if not installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Add to PATH
export PATH="$HOME/.cargo/bin:$PATH"
```

**Frontend (Node.js):**
```bash
# Ensure Node.js 18+ is installed
node --version  # Should show v18.0.0 or higher
```

### Step 3: Start the System

**Option A: Using Start Script (Recommended)**
```bash
chmod +x start.sh
./start.sh
```

**Option B: Manual Start**

Terminal 1 - Backend:
```bash
cd backend
uv sync  # Install dependencies
uv run uvicorn app.main:app --reload --port 8000
```

Terminal 2 - Frontend:
```bash
cd frontend
npm install  # Install dependencies
npm run dev
```

### Step 4: Access Dashboard

Open your browser:
- **Dashboard**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs

---

## 🎯 First Time Usage

1. **Select Environment**
   - Use dropdown at top-left to select UAT/Staging/Prod
   - Default is UAT

2. **Check Connection**
   - Visit Overview page
   - Look for data or connection errors
   - If errors, verify database credentials

3. **Explore Features**
   - Navigate using left sidebar
   - Try filtering by date range
   - Export data to CSV
   - Test auto-refresh

---

## 🔧 Troubleshooting

### Backend won't start
```bash
# Check if port 8000 is in use
lsof -i :8000

# Test database connection
psql -h $UAT_DB_HOST -U $UAT_DB_USER -d $UAT_DB_DATABASE
```

### Frontend won't start
```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install

# Check if port 3000 is in use
lsof -i :3000
```

### No data showing
- Verify database has tables: `credit_cost`, `credit_ledger`, `credit_balance`, `llm_usage_log`
- Check date range filter includes data
- Verify environment is correct
- Check browser console for errors

### Environment switch fails
- Test connection: `curl http://localhost:8000/api/health?env=uat`
- Verify credentials in `.env` for target environment
- Check PostgreSQL is running and accessible

---

## 📋 Next Steps

1. **Verify Data**
   - Check all 4 database tables have data
   - Confirm date ranges align with available data

2. **Configure Auto-Refresh**
   - Default: 30 seconds
   - Adjust in TopBar component if needed

3. **Set Up Monitoring**
   - Bookmark frequently used pages
   - Create alerts for cost thresholds
   - Schedule regular exports for reporting

4. **Customize**
   - Adjust date range defaults
   - Modify KPI calculations
   - Add custom features

---

## 📖 Documentation

- Full README: See `README.md`
- Usage Guide: See `USAGE.md`
- API Docs: http://localhost:8000/docs

---

## 🛟 Support

For issues or questions:
1. Check USAGE.md troubleshooting section
2. Review API documentation at /docs
3. Check browser console and backend logs
4. Contact development team

---

**Happy Monitoring! 🎉**
