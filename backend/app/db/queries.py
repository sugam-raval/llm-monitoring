"""Async database queries for all tables."""
from typing import Optional, Literal
from datetime import datetime, timedelta
from decimal import Decimal
import asyncpg


async def get_credit_costs(
    conn: asyncpg.Connection,
    is_active: Optional[bool] = None,
) -> list[dict]:
    """Get credit cost configurations."""
    query = 'SELECT * FROM public.credit_cost'
    params = []
    
    if is_active is not None:
        query += ' WHERE "isActive" = $1'
        params.append(is_active)
    
    query += ' ORDER BY feature'
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def get_credit_ledger(
    conn: asyncpg.Connection,
    business_id: Optional[int] = None,
    entry_type: Optional[str] = None,
    feature: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[dict], int]:
    """Get credit ledger entries with filters."""
    conditions = []
    params = []
    param_count = 1
    
    if business_id is not None:
        conditions.append(f'"businessId" = ${param_count}')
        params.append(business_id)
        param_count += 1
    
    if entry_type is not None:
        conditions.append(f'"entryType" = ${param_count}')
        params.append(entry_type)
        param_count += 1
    
    if feature is not None:
        conditions.append(f'feature = ${param_count}')
        params.append(feature)
        param_count += 1
    
    if start_date is not None:
        conditions.append(f'cts >= ${param_count}')
        params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        conditions.append(f'cts <= ${param_count}')
        params.append(end_date)
        param_count += 1
    
    where_clause = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    
    # Get total count
    count_query = f'SELECT COUNT(*) FROM public.credit_ledger{where_clause}'
    total = await conn.fetchval(count_query, *params)
    
    # Get paginated data
    data_query = f'''
        SELECT * FROM public.credit_ledger
        {where_clause}
        ORDER BY cts DESC
        LIMIT ${param_count} OFFSET ${param_count + 1}
    '''
    params.extend([limit, offset])
    
    rows = await conn.fetch(data_query, *params)
    return [dict(row) for row in rows], total


async def get_credit_balances(
    conn: asyncpg.Connection,
    business_id: Optional[int] = None,
) -> list[dict]:
    """Get credit balances."""
    query = 'SELECT * FROM public.credit_balance'
    params = []
    
    if business_id is not None:
        query += ' WHERE "businessId" = $1'
        params.append(business_id)
    
    query += ' ORDER BY "businessId"'
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def get_llm_usage_logs(
    conn: asyncpg.Connection,
    business_id: Optional[int] = None,
    user_id: Optional[int] = None,
    feature: Optional[str] = None,
    model: Optional[str] = None,
    success: Optional[bool] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 50,
    offset: int = 0,
) -> tuple[list[dict], int]:
    """Get LLM usage logs with filters."""
    conditions = []
    params = []
    param_count = 1
    
    if business_id is not None:
        conditions.append(f'business_id = ${param_count}')
        params.append(business_id)
        param_count += 1
    
    if user_id is not None:
        conditions.append(f'user_id = ${param_count}')
        params.append(user_id)
        param_count += 1
    
    if feature is not None:
        conditions.append(f'feature = ${param_count}')
        params.append(feature)
        param_count += 1
    
    if model is not None:
        conditions.append(f'model = ${param_count}')
        params.append(model)
        param_count += 1
    
    if success is not None:
        conditions.append(f'success = ${param_count}')
        params.append(success)
        param_count += 1
    
    if start_date is not None:
        conditions.append(f'created_at >= ${param_count}')
        params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        conditions.append(f'created_at <= ${param_count}')
        params.append(end_date)
        param_count += 1
    
    where_clause = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    
    # Get total count
    count_query = f'SELECT COUNT(*) FROM public.llm_usage_log{where_clause}'
    total = await conn.fetchval(count_query, *params)
    
    # Get paginated data
    data_query = f'''
        SELECT * FROM public.llm_usage_log
        {where_clause}
        ORDER BY created_at DESC
        LIMIT ${param_count} OFFSET ${param_count + 1}
    '''
    params.extend([limit, offset])
    
    rows = await conn.fetch(data_query, *params)
    return [dict(row) for row in rows], total


async def get_overview_metrics(
    conn: asyncpg.Connection,
    business_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> dict:
    """Get overview KPI metrics."""
    conditions = []
    params = []
    param_count = 1
    
    if business_id is not None:
        conditions.append(f'business_id = ${param_count}')
        params.append(business_id)
        param_count += 1
    
    if start_date is not None:
        conditions.append(f'created_at >= ${param_count}')
        params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        conditions.append(f'created_at <= ${param_count}')
        params.append(end_date)
        param_count += 1
    
    where_clause = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    
    query = f'''
        SELECT 
            COALESCE(SUM(cost_usd), 0) as total_cost_usd,
            COUNT(*) as total_requests,
            COUNT(DISTINCT business_id) as active_businesses,
            COALESCE(AVG(latency_ms), 0) as avg_latency_ms,
            COALESCE(SUM(tokens_in), 0) as total_tokens_in,
            COALESCE(SUM(tokens_out), 0) as total_tokens_out,
            COALESCE(SUM(CASE WHEN success THEN 1 ELSE 0 END)::float / NULLIF(COUNT(*), 0), 0) as success_rate
        FROM public.llm_usage_log
        {where_clause}
    '''
    
    row = await conn.fetchrow(query, *params)
    return dict(row) if row else {}


async def get_cost_by_feature(
    conn: asyncpg.Connection,
    business_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> list[dict]:
    """Get cost breakdown by feature."""
    conditions = []
    params = []
    param_count = 1
    
    if business_id is not None:
        conditions.append(f'business_id = ${param_count}')
        params.append(business_id)
        param_count += 1
    
    if start_date is not None:
        conditions.append(f'created_at >= ${param_count}')
        params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        conditions.append(f'created_at <= ${param_count}')
        params.append(end_date)
        param_count += 1
    
    where_clause = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    
    query = f'''
        SELECT 
            feature,
            COALESCE(SUM(cost_usd), 0) as total_cost,
            COUNT(*) as request_count,
            COALESCE(AVG(cost_usd), 0) as avg_cost,
            COALESCE(SUM(tokens_in), 0) as total_tokens_in,
            COALESCE(SUM(tokens_out), 0) as total_tokens_out
        FROM public.llm_usage_log
        {where_clause}
        GROUP BY feature
        ORDER BY total_cost DESC
    '''
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def get_cost_by_business(
    conn: asyncpg.Connection,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = 10,
) -> list[dict]:
    """Get cost breakdown by business (top N)."""
    conditions = []
    params = []
    param_count = 1
    
    if start_date is not None:
        conditions.append(f'created_at >= ${param_count}')
        params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        conditions.append(f'created_at <= ${param_count}')
        params.append(end_date)
        param_count += 1
    
    where_clause = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    
    query = f'''
        SELECT 
            business_id,
            COALESCE(SUM(cost_usd), 0) as total_cost,
            COUNT(*) as request_count,
            COALESCE(AVG(cost_usd), 0) as avg_cost
        FROM public.llm_usage_log
        {where_clause}
        GROUP BY business_id
        ORDER BY total_cost DESC
        LIMIT ${param_count}
    '''
    params.append(limit)
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def get_cost_by_model(
    conn: asyncpg.Connection,
    business_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> list[dict]:
    """Get cost breakdown by model."""
    conditions = []
    params = []
    param_count = 1
    
    if business_id is not None:
        conditions.append(f'business_id = ${param_count}')
        params.append(business_id)
        param_count += 1
    
    if start_date is not None:
        conditions.append(f'created_at >= ${param_count}')
        params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        conditions.append(f'created_at <= ${param_count}')
        params.append(end_date)
        param_count += 1
    
    where_clause = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    
    query = f'''
        SELECT 
            model,
            COALESCE(SUM(cost_usd), 0) as total_cost,
            COUNT(*) as request_count,
            COALESCE(AVG(cost_usd), 0) as avg_cost,
            COALESCE(AVG(latency_ms), 0) as avg_latency_ms
        FROM public.llm_usage_log
        {where_clause}
        GROUP BY model
        ORDER BY total_cost DESC
    '''
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def get_cost_over_time(
    conn: asyncpg.Connection,
    business_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    interval: Literal["hour", "day"] = "day",
) -> list[dict]:
    """Get cost time series data."""
    conditions = []
    params = []
    param_count = 1
    
    if business_id is not None:
        conditions.append(f'business_id = ${param_count}')
        params.append(business_id)
        param_count += 1
    
    if start_date is not None:
        conditions.append(f'created_at >= ${param_count}')
        params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        conditions.append(f'created_at <= ${param_count}')
        params.append(end_date)
        param_count += 1
    
    where_clause = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    
    trunc_func = 'date_trunc' + f"('{interval}', created_at)"
    
    query = f'''
        SELECT 
            {trunc_func} as time_bucket,
            COALESCE(SUM(cost_usd), 0) as total_cost,
            COUNT(*) as request_count
        FROM public.llm_usage_log
        {where_clause}
        GROUP BY time_bucket
        ORDER BY time_bucket
    '''
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def get_usage_by_model(
    conn: asyncpg.Connection,
    business_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> list[dict]:
    """Get usage distribution by model."""
    conditions = []
    params = []
    param_count = 1
    
    if business_id is not None:
        conditions.append(f'business_id = ${param_count}')
        params.append(business_id)
        param_count += 1
    
    if start_date is not None:
        conditions.append(f'created_at >= ${param_count}')
        params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        conditions.append(f'created_at <= ${param_count}')
        params.append(end_date)
        param_count += 1
    
    where_clause = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    
    query = f'''
        SELECT 
            model,
            COUNT(*) as request_count,
            COALESCE(SUM(tokens_in), 0) as total_tokens_in,
            COALESCE(SUM(tokens_out), 0) as total_tokens_out,
            COALESCE(SUM(CASE WHEN success THEN 1 ELSE 0 END)::float / NULLIF(COUNT(*), 0), 0) as success_rate
        FROM public.llm_usage_log
        {where_clause}
        GROUP BY model
        ORDER BY request_count DESC
    '''
    
    rows = await conn.fetch(query, *params)
    return [dict(row) for row in rows]


async def get_feature_statistics(
    conn: asyncpg.Connection,
    business_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> list[dict]:
    """Get detailed feature statistics."""
    # First get credit costs
    credit_costs = {}
    cost_rows = await conn.fetch('SELECT feature, "costPerUnit", "isActive" FROM public.credit_cost')
    for row in cost_rows:
        credit_costs[row['feature']] = {
            'cost_per_unit': row['costPerUnit'],
            'is_active': row['isActive']
        }
    
    # Get usage statistics
    conditions = []
    params = []
    param_count = 1
    
    if business_id is not None:
        conditions.append(f'business_id = ${param_count}')
        params.append(business_id)
        param_count += 1
    
    if start_date is not None:
        conditions.append(f'created_at >= ${param_count}')
        params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        conditions.append(f'created_at <= ${param_count}')
        params.append(end_date)
        param_count += 1
    
    where_clause = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
    
    query = f'''
        SELECT 
            feature,
            COUNT(*) as total_usage,
            COALESCE(SUM(cost_usd), 0) as total_cost_usd,
            COALESCE(AVG(latency_ms), 0) as avg_latency_ms,
            COALESCE(SUM(CASE WHEN success THEN 1 ELSE 0 END)::float / NULLIF(COUNT(*), 0), 0) as success_rate
        FROM public.llm_usage_log
        {where_clause}
        GROUP BY feature
        ORDER BY total_cost_usd DESC
    '''
    
    rows = await conn.fetch(query, *params)
    result = []
    for row in rows:
        feature_data = dict(row)
        # Add credit cost info if available
        if row['feature'] in credit_costs:
            feature_data.update(credit_costs[row['feature']])
        else:
            feature_data['cost_per_unit'] = None
            feature_data['is_active'] = None
        result.append(feature_data)
    
    return result


async def get_business_statistics(
    conn: asyncpg.Connection,
    business_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> list[dict]:
    """Get business statistics with balance information."""
    # Get balances
    balance_query = 'SELECT "businessId", balance FROM public.credit_balance'
    balance_params = []
    if business_id is not None:
        balance_query += ' WHERE "businessId" = $1'
        balance_params.append(business_id)
    
    balances = {}
    balance_rows = await conn.fetch(balance_query, *balance_params)
    for row in balance_rows:
        balances[row['businessId']] = row['balance']
    
    # Get ledger totals
    ledger_conditions = []
    ledger_params = []
    param_count = 1
    
    if business_id is not None:
        ledger_conditions.append(f'"businessId" = ${param_count}')
        ledger_params.append(business_id)
        param_count += 1
    
    if start_date is not None:
        ledger_conditions.append(f'cts >= ${param_count}')
        ledger_params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        ledger_conditions.append(f'cts <= ${param_count}')
        ledger_params.append(end_date)
        param_count += 1
    
    ledger_where = ' WHERE ' + ' AND '.join(ledger_conditions) if ledger_conditions else ''
    
    ledger_query = f'''
        SELECT 
            "businessId",
            COALESCE(SUM(CASE WHEN "entryType" = 'deduction' THEN ABS(amount) ELSE 0 END), 0) as total_deductions,
            COALESCE(SUM(CASE WHEN "entryType" = 'addition' THEN amount ELSE 0 END), 0) as total_additions,
            MAX(cts) as last_activity
        FROM public.credit_ledger
        {ledger_where}
        GROUP BY "businessId"
    '''
    
    # Get usage totals
    usage_conditions = []
    usage_params = []
    param_count = 1
    
    if business_id is not None:
        usage_conditions.append(f'business_id = ${param_count}')
        usage_params.append(business_id)
        param_count += 1
    
    if start_date is not None:
        usage_conditions.append(f'created_at >= ${param_count}')
        usage_params.append(start_date)
        param_count += 1
    
    if end_date is not None:
        usage_conditions.append(f'created_at <= ${param_count}')
        usage_params.append(end_date)
        param_count += 1
    
    usage_where = ' WHERE ' + ' AND '.join(usage_conditions) if usage_conditions else ''
    
    usage_query = f'''
        SELECT 
            business_id,
            COUNT(*) as total_requests,
            COALESCE(SUM(cost_usd), 0) as total_cost_usd
        FROM public.llm_usage_log
        {usage_where}
        GROUP BY business_id
    '''
    
    # Combine results
    ledger_rows = await conn.fetch(ledger_query, *ledger_params)
    usage_rows = await conn.fetch(usage_query, *usage_params)
    
    ledger_data = {row['businessId']: dict(row) for row in ledger_rows}
    usage_data = {row['business_id']: dict(row) for row in usage_rows}
    
    # Get all business IDs
    all_business_ids = set(balances.keys()) | set(ledger_data.keys()) | set(usage_data.keys())
    if business_id is not None:
        all_business_ids = {business_id} & all_business_ids
    
    result = []
    for bid in sorted(all_business_ids):
        result.append({
            'business_id': bid,
            'current_balance': balances.get(bid, Decimal(0)),
            'total_deductions': ledger_data.get(bid, {}).get('total_deductions', Decimal(0)),
            'total_additions': ledger_data.get(bid, {}).get('total_additions', Decimal(0)),
            'total_requests': usage_data.get(bid, {}).get('total_requests', 0),
            'total_cost_usd': usage_data.get(bid, {}).get('total_cost_usd', Decimal(0)),
            'last_activity': ledger_data.get(bid, {}).get('last_activity'),
        })
    
    return result
