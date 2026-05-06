# LLM Monitoring System - Usage Guide

Complete guide for using the LLM Monitoring System dashboard and API.

## Table of Contents
1. [Getting Started](#getting-started)
2. [Dashboard Features](#dashboard-features)
3. [API Documentation](#api-documentation)
4. [Database Schema](#database-schema)
5. [Common Tasks](#common-tasks)
6. [Troubleshooting](#troubleshooting)

---

## Getting Started

### First Time Setup

1. **Configure Database Connections**

Edit the `.env` file with your database credentials for each environment:

```env
# UAT Environment
UAT_DB_HOST=uat-db.example.com
UAT_DB_PORT=5432
UAT_DB_DATABASE=llm_monitoring_uat
UAT_DB_USER=monitoring_user
UAT_DB_PASSWORD=secure_password

# Staging Environment
STAGING_DB_HOST=staging-db.example.com
# ... (similar pattern)

# Production Environment
PROD_DB_HOST=prod-db.example.com
# ... (similar pattern)
```

2. **Start the Backend**

```bash
cd backend
uv run uvicorn app.main:app --reload --port 8000
```

3. **Start the Frontend**

```bash
cd frontend
npm run dev
```

4. **Access the Dashboard**

Open your browser to `http://localhost:3000`

---

## Dashboard Features

### 1. Overview Dashboard (`/`)

**Purpose**: High-level summary of LLM usage and costs

**Key Metrics (KPI Cards)**:
- **Total Cost**: Aggregate USD cost across all LLM API calls
- **Total Requests**: Number of API requests made
- **Active Businesses**: Count of unique business IDs with activity
- **Avg Latency**: Mean response time in milliseconds

**Visualizations**:
- **Cost Trend**: 30-day time series showing daily cost accumulation
- **Top 5 Features by Cost**: Bar chart of most expensive features
- **Recent Activity Table**: Last 20 LLM requests with full details

**Use Cases**:
- Daily health check of LLM spending
- Quick identification of cost spikes
- Monitoring system performance (latency, success rates)

---

### 2. Cost Analysis (`/cost`)

**Purpose**: Detailed cost breakdown and analysis

**Features**:
- **Total Cost Summary**: Aggregate costs with date range filter
- **Cost by Feature**: Which features consume the most budget?
- **Cost by Business**: Which customers are the highest spenders?
- **Cost by Model**: Breakdown by LLM model (GPT-4, GPT-3.5, etc.)
- **Cost Over Time**: Time series with configurable interval (hour/day)

**Filters**:
- Date range (24h, 7d, 30d, custom)
- Business ID (filter to specific customer)
- Time interval granularity (hourly or daily)

**Use Cases**:
- Monthly budget tracking and forecasting
- Identify cost optimization opportunities
- Customer billing and chargeback
- Feature ROI analysis

---

### 3. Usage Analytics (`/usage`)

**Purpose**: Analyze API usage patterns and performance

**Metrics**:
- **Total Tokens**: Input and output token counts
- **Model Distribution**: Usage percentage per LLM model
- **Success Rate**: Percentage of successful vs failed requests
- **Latency Analysis**: Performance metrics by feature
- **Token Usage Over Time**: Trend analysis

**Visualizations**:
- Token usage line chart (tokens_in vs tokens_out)
- Model distribution pie chart
- Success rate bar chart by feature
- Latency heatmap (time of day × feature)

**Use Cases**:
- Capacity planning and scaling decisions
- Performance monitoring and optimization
- Error rate tracking and alerting
- Model selection and comparison

---

### 4. Feature Monitoring (`/features`)

**Purpose**: Feature-level performance and cost tracking

**Data Displayed**:
- Feature name
- Cost per unit (from credit_cost table)
- Total usage count
- Total cost (USD)
- Average latency
- Success rate
- Active/inactive status

**Actions**:
- Click feature for drill-down view
- Filter by active/inactive
- Export to CSV

**Use Cases**:
- Feature health monitoring
- Cost per feature optimization
- Identify underperforming features
- Track feature adoption

---

### 5. Business Analytics (`/businesses`)

**Purpose**: Customer-level usage and billing

**Data Displayed**:
- Business ID
- Current credit balance
- Total deductions (spending)
- Total additions (top-ups)
- Request count
- Total cost
- Last activity timestamp

**Actions**:
- Click business for detailed view
- View balance trends
- Filter by date range
- Export billing data

**Use Cases**:
- Customer billing reconciliation
- Credit top-up alerts
- Usage-based pricing analysis
- Customer segmentation

---

### 6. LLM Logs (`/logs`)

**Purpose**: Detailed request-level logging

**Columns**:
- Timestamp
- Business ID & User ID
- Feature name
- Model used
- Endpoint called
- Tokens in/out
- Cost (USD)
- Latency (ms)
- Cached (true/false)
- Success/Error status
- Error message
- Request ID (for debugging)

**Filters**:
- Date range
- Business ID
- User ID
- Feature
- Model
- Success status
- Search by request ID

**Actions**:
- Export to CSV (up to 10,000 records)
- Server-side pagination (50 records/page)

**Use Cases**:
- Debugging specific API calls
- Audit trail for compliance
- Performance troubleshooting
- Cost attribution to specific requests

---

### 7. Credit Management (`/credits`)

**Purpose**: Credit system administration

**Sections**:

**Credit Costs**:
- Feature → cost per unit mapping
- Active/inactive status
- Description

**Credit Ledger**:
- Transaction history (additions & deductions)
- Entry type (addition, deduction)
- Amount and balance after
- Reference ID for traceability
- Metadata (JSON)

**Credit Balances**:
- Current balance per business
- Last updated timestamp

**Use Cases**:
- Configure feature pricing
- Audit credit transactions
- Balance monitoring
- Revenue tracking

---

## API Documentation

### Base URL

```
http://localhost:8000
```

### Authentication

Currently no authentication required (internal tool). Add auth headers if enabled.

### Common Parameters

All endpoints support these query parameters:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `env` | string | Target environment (`uat`, `staging`, `prod`) | `uat` |
| `business_id` | integer | Filter by business ID | `null` (all) |
| `start_date` | ISO8601 | Start of date range | 30 days ago |
| `end_date` | ISO8601 | End of date range | now |

### Endpoints

#### Health Check

```http
GET /api/health?env=uat
```

**Response**:
```json
{
  "status": "healthy",
  "environment": "uat",
  "database_status": {
    "status": "connected",
    "environment": "uat",
    "version": "PostgreSQL 14.5..."
  }
}
```

#### Overview Metrics

```http
GET /api/overview?env=uat&start_date=2026-04-01T00:00:00Z&end_date=2026-05-01T00:00:00Z
```

**Response**:
```json
{
  "total_cost_usd": 1234.56,
  "total_requests": 50000,
  "active_businesses": 25,
  "avg_latency_ms": 350,
  "total_tokens_in": 1000000,
  "total_tokens_out": 500000,
  "success_rate": 0.985,
  "date_range": {
    "start": "2026-04-01T00:00:00Z",
    "end": "2026-05-01T00:00:00Z"
  },
  "environment": "uat"
}
```

#### Cost Analysis

```http
GET /api/cost-analysis?env=uat&interval=day
```

**Response**:
```json
{
  "total_cost": 1234.56,
  "cost_by_feature": [
    {
      "feature": "llm:review_generation",
      "total_cost": 567.89,
      "request_count": 10000,
      "avg_cost": 0.056789
    }
  ],
  "cost_by_business": [...],
  "cost_by_model": [...],
  "cost_over_time": [
    {
      "time_bucket": "2026-04-01T00:00:00Z",
      "total_cost": 45.67,
      "request_count": 800
    }
  ]
}
```

#### LLM Logs

```http
GET /api/llm-logs?env=uat&feature=llm:review_generation&page=1&page_size=50
```

**Response**:
```json
{
  "data": [
    {
      "id": 12345,
      "business_id": 8209,
      "user_id": 1001,
      "feature": "llm:review_generation",
      "model": "gpt-4",
      "tokens_in": 150,
      "tokens_out": 75,
      "cost_usd": 0.0045,
      "latency_ms": 1250,
      "success": true,
      "created_at": "2026-05-05T14:30:00Z"
    }
  ],
  "total": 10000,
  "page": 1,
  "page_size": 50,
  "total_pages": 200
}
```

#### Export to CSV

Add `export=csv` parameter to any endpoint that returns data:

```http
GET /api/llm-logs?env=prod&export=csv
```

**Response**: CSV file download

---

## Database Schema

### 1. credit_cost

Configuration table for feature costs.

```sql
CREATE TABLE public.credit_cost (
    id SERIAL PRIMARY KEY,
    cts TIMESTAMPTZ DEFAULT now() NOT NULL,
    uts TIMESTAMPTZ DEFAULT now() NOT NULL,
    feature VARCHAR(64) UNIQUE NOT NULL,
    "costPerUnit" NUMERIC(10, 4) NOT NULL,
    description TEXT,
    "isActive" BOOLEAN DEFAULT true NOT NULL
);
```

**Example**:
```
| id | feature                  | costPerUnit | isActive |
|----|--------------------------|-------------|----------|
| 1  | llm:review_generation    | 5.0000      | true     |
| 2  | llm:image_generation     | 10.0000     | true     |
```

### 2. credit_ledger

Transaction history of credit usage.

```sql
CREATE TABLE public.credit_ledger (
    id BIGSERIAL PRIMARY KEY,
    cts TIMESTAMPTZ DEFAULT now() NOT NULL,
    "businessId" INTEGER NOT NULL,
    "entryType" VARCHAR(32) NOT NULL,  -- 'addition' or 'deduction'
    feature VARCHAR(64),
    amount NUMERIC(12, 4) NOT NULL,
    "balanceAfter" NUMERIC(12, 4) NOT NULL,
    description TEXT,
    "referenceId" VARCHAR(128),
    metadata JSONB
);
```

### 3. credit_balance

Current balance per business.

```sql
CREATE TABLE public.credit_balance (
    id SERIAL PRIMARY KEY,
    cts TIMESTAMPTZ DEFAULT now() NOT NULL,
    uts TIMESTAMPTZ DEFAULT now() NOT NULL,
    "businessId" INTEGER UNIQUE NOT NULL,
    balance NUMERIC(12, 4) DEFAULT 0 NOT NULL
);
```

### 4. llm_usage_log

Detailed LLM API request logs.

```sql
CREATE TABLE public.llm_usage_log (
    id BIGSERIAL PRIMARY KEY,
    business_id INTEGER,
    user_id INTEGER,
    feature VARCHAR(64) NOT NULL,
    model VARCHAR(64) NOT NULL,
    endpoint VARCHAR(128),
    tokens_in INTEGER DEFAULT 0 NOT NULL,
    tokens_out INTEGER DEFAULT 0 NOT NULL,
    cost_usd NUMERIC(10, 6) DEFAULT 0 NOT NULL,
    latency_ms INTEGER DEFAULT 0 NOT NULL,
    cached BOOLEAN DEFAULT false NOT NULL,
    success BOOLEAN DEFAULT true NOT NULL,
    error_message TEXT,
    request_id VARCHAR(64) UNIQUE NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now() NOT NULL
);
```

---

## Common Tasks

### Task 1: Check Monthly Costs

1. Navigate to **Cost Analysis** page
2. Set date range to current month
3. Review total cost and breakdown by feature
4. Export data for reporting

### Task 2: Debug Failed Request

1. Go to **LLM Logs** page
2. Filter by `success = false`
3. Search by request_id if known
4. Review error_message column
5. Cross-reference with application logs

### Task 3: Monitor Specific Customer

1. Select business from top filter dropdown
2. Navigate to **Business Analytics**
3. Review current balance and usage
4. Check for anomalies in spending pattern

### Task 4: Analyze Feature Performance

1. Go to **Features** page
2. Sort by average latency or cost
3. Click feature for detailed drill-down
4. Review success rate and error patterns

### Task 5: Export Billing Data

1. Navigate to **Credits** page
2. Select date range for billing period
3. Filter by entry_type = "deduction"
4. Click "Export CSV"
5. Open in Excel for invoice generation

---

## Troubleshooting

### Problem: No Data Showing

**Check**:
1. Is backend running? Visit `http://localhost:8000/docs`
2. Is database accessible? Check `/api/health` endpoint
3. Is environment correctly selected? Verify top-left dropdown
4. Are there records in the selected date range?

### Problem: Environment Switch Failed

**Solutions**:
1. Check database credentials in `.env`
2. Verify network connectivity to database
3. Check PostgreSQL logs for connection errors
4. Ensure database user has SELECT permissions

### Problem: Slow Dashboard Loading

**Optimizations**:
1. Reduce date range to smaller window
2. Use business filter to narrow data
3. Check database query performance
4. Verify indexes exist on key columns

### Problem: CSV Export Not Working

**Verify**:
1. Check browser's download settings
2. Look for popup blocker interference
3. Check backend logs for export errors
4. Try smaller data range (< 10,000 records)

---

## Advanced Usage

### Custom Date Ranges

Click "Custom" in date picker to specify exact timestamps:

```
Start: 2026-04-15 09:00
End: 2026-04-16 17:00
```

Useful for analyzing specific incidents or time windows.

### Keyboard Shortcuts

- `Ctrl+R`: Refresh current page data
- `Ctrl+E`: Export current view (when available)
- `Esc`: Close modal dialogs

### API Integration

Use the API client in other applications:

```python
import requests

response = requests.get(
    "http://localhost:8000/api/overview",
    params={"env": "prod"}
)
data = response.json()
print(f"Total cost: ${data['total_cost_usd']}")
```

---

## Best Practices

1. **Regular Monitoring**: Check Overview dashboard daily for anomalies
2. **Cost Alerts**: Set up notifications when daily costs exceed threshold
3. **Data Retention**: Export historical data monthly for long-term storage
4. **Environment Discipline**: Always double-check which environment is selected
5. **Audit Trail**: Use request_id for tracking issues across systems

---

**Questions or Issues?**  
Contact the development team or file an issue in the project repository.

**Last Updated**: May 2026  
**Version**: 1.0.0
