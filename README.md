# LLM Monitoring System

A production-ready, multi-environment LLM cost and usage monitoring dashboard with comprehensive analytics, real-time tracking, and detailed reporting capabilities.

## 🚀 Features

- **Multi-Environment Support**: Seamlessly switch between UAT, Staging, and Production databases
- **Real-Time Monitoring**: Track LLM API costs, usage, latency, and success rates
- **Comprehensive Analytics**:
  - Overview dashboard with KPI cards
  - Cost analysis by feature, business, and model
  - Usage analytics with token tracking
  - Feature-level performance monitoring
  - Business-level consumption tracking
  - Detailed LLM request logs
  - Credit management system
- **Interactive Visualizations**: Line charts, bar charts, and pie charts using Recharts
- **Data Export**: CSV export functionality for all data tables
- **Auto-Refresh**: Configurable automatic data refresh intervals
- **Responsive Design**: Mobile-friendly interface built with Tailwind CSS

## 📋 Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Package Manager**: UV
- **Database**: PostgreSQL with asyncpg
- **API**: Async RESTful API with multi-environment connection pooling

### Frontend
- **Framework**: Next.js 14+ (App Router)
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **Icons**: Lucide React
- **State Management**: React Context API
- **Type Safety**: TypeScript

## 📁 Project Structure

```
llm-monitoring/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/      # API endpoint definitions
│   │   ├── db/
│   │   │   ├── connection.py   # Multi-env connection manager
│   │   │   └── queries.py      # Database query functions
│   │   ├── models/
│   │   │   └── schemas.py      # Pydantic models
│   │   ├── config.py           # Configuration management
│   │   └── main.py             # FastAPI application
│   └── pyproject.toml          # UV dependencies
├── frontend/
│   ├── app/                    # Next.js pages
│   ├── components/
│   │   ├── ui/                 # Reusable UI components
│   │   ├── layout/             # Layout components
│   │   ├── charts/             # Chart wrappers
│   │   └── filters/            # Filter components
│   ├── lib/
│   │   ├── api.ts              # API client
│   │   ├── contexts/           # React contexts
│   │   └── formatters.ts       # Utility functions
│   └── package.json
├── .env.example                # Environment variables template
├── .gitignore
├── README.md
└── USAGE.md
```

## 🛠️ Installation & Setup

### Prerequisites

- Python 3.11+ with UV package manager installed
- Node.js 18+ with npm
- PostgreSQL 14+ running and accessible
- Access to your UAT, Staging, and Production databases

### Step 1: Clone and Setup Environment

```bash
cd llm-monitoring

# Copy environment template
cp .env.example .env

# Edit .env with your actual database credentials
nano .env
```

### Step 2: Backend Setup

```bash
cd backend

# Install dependencies with UV
uv sync

# Or install manually if uv sync doesn't work
uv pip install fastapi uvicorn asyncpg pydantic pydantic-settings python-dotenv pandas

# Run the backend server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at `http://localhost:8000`
- API documentation: `http://localhost:8000/docs`
- Alternative docs: `http://localhost:8000/redoc`

### Step 3: Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Install additional required packages if not already included
npm install recharts date-fns lucide-react clsx tailwind-merge

# Run the development server
npm run dev
```

The frontend dashboard will be available at `http://localhost:3000`

## 🔧 Configuration

### Environment Variables

Edit `.env` file in the project root:

```env
# UAT Database
UAT_DB_HOST=your-uat-host
UAT_DB_PORT=5432
UAT_DB_DATABASE=llm_monitoring_uat
UAT_DB_USER=your-user
UAT_DB_PASSWORD=your-password

# Staging Database
STAGING_DB_HOST=your-staging-host
STAGING_DB_PORT=5432
STAGING_DB_DATABASE=llm_monitoring_staging
STAGING_DB_USER=your-user
STAGING_DB_PASSWORD=your-password

# Production Database
PROD_DB_HOST=your-prod-host
PROD_DB_PORT=5432
PROD_DB_DATABASE=llm_monitoring_prod
PROD_DB_USER=your-user
PROD_DB_PASSWORD=your-password

# API Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
API_PREFIX=/api
```

### Frontend Configuration

Create `.env.local` in the `frontend/` directory:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📊 Database Schema

The system monitors 4 main PostgreSQL tables:

1. **credit_cost**: Feature cost configuration
2. **credit_ledger**: Credit usage history
3. **credit_balance**: Current business balances
4. **llm_usage_log**: Detailed LLM API request logs

See `USAGE.md` for complete schema definitions and query examples.

## 🚀 Usage

1. **Start Backend**: Run FastAPI server on port 8000
2. **Start Frontend**: Run Next.js dev server on port 3000
3. **Switch Environment**: Use the dropdown in the top-left to switch between UAT/Staging/Prod
4. **Navigate**: Use the left sidebar to access different dashboard views
5. **Filter Data**: Use date range picker and business filter to narrow down data
6. **Export Data**: Click export buttons to download CSV files
7. **Refresh**: Use the refresh button or wait for auto-refresh (default 30s)

## 📖 API Endpoints

### Health & Environment
- `GET /api/health` - Check API and database health
- `GET /api/environments` - List available environments
- `POST /api/switch-environment` - Switch active environment

### Analytics
- `GET /api/overview` - Overview KPIs
- `GET /api/cost-analysis` - Cost breakdown and trends
- `GET /api/usage-analytics` - Usage metrics and model distribution
- `GET /api/feature-stats` - Feature-level statistics
- `GET /api/business-stats` - Business-level statistics

### Credits & Logs
- `GET /api/credit-costs` - Credit cost configurations
- `GET /api/credit-ledger` - Credit transaction history
- `GET /api/credit-balances` - Current balances
- `GET /api/llm-logs` - LLM usage logs with filters
- `GET /api/llm-logs/recent` - Recent activity

All endpoints support `env` query parameter (`uat`, `staging`, `prod`) to specify the target database.

## 🐛 Troubleshooting

### Backend Issues

**Database Connection Failed**
- Verify database credentials in `.env`
- Check PostgreSQL is running and accessible
- Ensure firewall allows connection to database port

**UV Command Not Found**
- Install UV: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Add to PATH: `export PATH="$HOME/.cargo/bin:$PATH"`

### Frontend Issues

**API Connection Failed**
- Verify backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Inspect browser console for CORS errors

**Dependencies Missing**
```bash
cd frontend
npm install recharts date-fns lucide-react clsx tailwind-merge
```

## 📝 Development

### Running Tests

```bash
# Backend tests (when implemented)
cd backend
uv run pytest

# Frontend tests (when implemented)
cd frontend
npm test
```

### Building for Production

```bash
# Backend
cd backend
# Deploy using Docker or systemd service

# Frontend
cd frontend
npm run build
npm start
```

## 🤝 Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly across all environments
4. Submit a pull request

## 📄 License

Proprietary - Internal use only

## 👥 Support

For issues or questions, contact the development team.

---

**Version**: 1.0.0  
**Last Updated**: May 2026
