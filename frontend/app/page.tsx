"use client";

import { useState, useEffect, useCallback } from "react";
import { TopBar } from "@/components/layout/TopBar";
import { KPICard } from "@/components/ui/kpi-card";
import { LineChart } from "@/components/charts/LineChart";
import { BarChart } from "@/components/charts/BarChart";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { ErrorState } from "@/components/ui/error-state";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { apiClient } from "@/lib/api";
import { formatCurrency, formatNumber, formatDisplayDate } from "@/lib/formatters";
import { DollarSign, Activity, Building2, Clock } from "lucide-react";

export default function OverviewPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<any>(null);
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date());

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [overview, costAnalysis, recentLogs] = await Promise.all([
        apiClient.getOverview(),
        apiClient.getCostAnalysis({ interval: "day" }),
        apiClient.getRecentLogs(20),
      ]);

      setData({
        overview,
        costAnalysis,
        recentLogs,
      });
      setLastUpdated(new Date());
    } catch (err: any) {
      console.error("Failed to fetch overview data:", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  // Show error state if there's an error
  if (error && !loading) {
    const errorType = error.configRequired ? "config" : 
                     error.status === 503 ? "connection" : "general";
    
    return (
      <div className="h-full">
        <TopBar onRefresh={fetchData} refreshing={loading} lastUpdated={lastUpdated} />
        <ErrorState
          title={error.type || "LLM Monitoring Not Available"}
          message={error.message || "Unable to connect to the monitoring system"}
          type={errorType}
          environment={error.environment || apiClient.getEnvironment()}
        />
      </div>
    );
  }

  if (loading || !data) {
    return (
      <div className="h-full">
        <TopBar />
        <div className="p-6">
          <div className="animate-pulse space-y-4">
            <div className="h-32 bg-gray-200 rounded"></div>
            <div className="h-64 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  const { overview, costAnalysis, recentLogs } = data;

  return (
    <div className="h-full">
      <TopBar onRefresh={fetchData} refreshing={loading} lastUpdated={lastUpdated} />
      
      <div className="p-6 space-y-6">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">Overview</h1>
          <p className="text-gray-500 mt-1">LLM usage and cost monitoring dashboard</p>
        </div>

        {/* KPI Cards */}
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <KPICard
            title="Total Cost"
            value={formatCurrency(overview.total_cost_usd || 0)}
            description="Total LLM API costs"
            icon={<DollarSign className="h-4 w-4" />}
          />
          <KPICard
            title="Total Requests"
            value={formatNumber(overview.total_requests || 0)}
            description="Number of API calls"
            icon={<Activity className="h-4 w-4" />}
          />
          <KPICard
            title="Active Businesses"
            value={overview.active_businesses || 0}
            description="Unique business IDs"
            icon={<Building2 className="h-4 w-4" />}
          />
          <KPICard
            title="Avg Latency"
            value={`${Math.round(overview.avg_latency_ms || 0)}ms`}
            description="Average response time"
            icon={<Clock className="h-4 w-4" />}
          />
        </div>

        {/* Charts */}
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <CardTitle>Cost Trend (Last 30 Days)</CardTitle>
            </CardHeader>
            <CardContent>
              <LineChart
                data={costAnalysis.cost_over_time || []}
                xKey="time_bucket"
                yKeys={[
                  { key: "total_cost", name: "Cost", color: "#3b82f6" },
                ]}
                formatY="currency"
                height={250}
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Top 5 Features by Cost</CardTitle>
            </CardHeader>
            <CardContent>
              <BarChart
                data={(costAnalysis.cost_by_feature || []).slice(0, 5)}
                xKey="feature"
                yKeys={[
                  { key: "total_cost", name: "Cost", color: "#10b981" },
                ]}
                formatY="currency"
                height={250}
              />
            </CardContent>
          </Card>
        </div>

        {/* Recent Activity */}
        <Card>
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Timestamp</TableHead>
                  <TableHead>Business ID</TableHead>
                  <TableHead>Feature</TableHead>
                  <TableHead>Model</TableHead>
                  <TableHead>Tokens In/Out</TableHead>
                  <TableHead>Cost</TableHead>
                  <TableHead>Latency</TableHead>
                  <TableHead>Status</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {(recentLogs.logs || []).map((log: any) => (
                  <TableRow key={log.id}>
                    <TableCell className="text-xs">
                      {formatDisplayDate(log.created_at)}
                    </TableCell>
                    <TableCell>{log.business_id || "N/A"}</TableCell>
                    <TableCell className="font-medium">{log.feature}</TableCell>
                    <TableCell>{log.model}</TableCell>
                    <TableCell className="text-xs">
                      {formatNumber(log.tokens_in)} / {formatNumber(log.tokens_out)}
                    </TableCell>
                    <TableCell>{formatCurrency(log.cost_usd)}</TableCell>
                    <TableCell>{log.latency_ms}ms</TableCell>
                    <TableCell>
                      <span
                        className={`inline-flex items-center rounded-full px-2 py-1 text-xs font-medium ${
                          log.success
                            ? "bg-green-100 text-green-800"
                            : "bg-red-100 text-red-800"
                        }`}
                      >
                        {log.success ? "Success" : "Error"}
                      </span>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
