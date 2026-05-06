"use client";

import { useState, useEffect, useCallback } from "react";
import { TopBar } from "@/components/layout/TopBar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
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
import { Download, Search, ChevronLeft, ChevronRight } from "lucide-react";

export default function LogsPage() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<any>(null);
  const [lastUpdated, setLastUpdated] = useState<Date>(new Date());
  
  // Filters
  const [businessId, setBusinessId] = useState<string>("");
  const [feature, setFeature] = useState<string>("");
  const [model, setModel] = useState<string>("");
  const [successFilter, setSuccessFilter] = useState<string>("all");
  const [searchRequestId, setSearchRequestId] = useState<string>("");
  const [page, setPage] = useState(1);
  const pageSize = 50;

  const fetchData = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params: any = {
        page,
        page_size: pageSize,
      };
      
      if (businessId) params.business_id = parseInt(businessId);
      if (feature) params.feature = feature;
      if (model) params.model = model;
      if (successFilter !== "all") {
        params.success = successFilter === "success";
      }

      const logs = await apiClient.getLLMLogs(params);
      
      setData(logs);
      setLastUpdated(new Date());
    } catch (err: any) {
      console.error("Failed to fetch logs:", err);
      setError(err);
    } finally {
      setLoading(false);
    }
  }, [page, businessId, feature, model, successFilter]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleExport = () => {
    const params: any = {};
    if (businessId) params.business_id = businessId;
    if (feature) params.feature = feature;
    if (model) params.model = model;
    if (successFilter !== "all") params.success = successFilter === "success";
    
    const url = apiClient.getExportUrl("/api/llm-logs", params);
    window.open(url, "_blank");
  };

  const handlePageChange = (newPage: number) => {
    setPage(newPage);
  };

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

  if (loading && !data) {
    return (
      <div className="h-full">
        <TopBar />
        <div className="p-6">
          <div className="animate-pulse space-y-4">
            <div className="h-32 bg-gray-200 rounded"></div>
            <div className="h-96 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full">
      <TopBar onRefresh={fetchData} refreshing={loading} lastUpdated={lastUpdated} />
      
      <div className="p-6 space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">LLM Logs</h1>
            <p className="text-gray-500 mt-1">Detailed request-level logging and debugging</p>
          </div>
          <Button onClick={handleExport} variant="outline">
            <Download className="h-4 w-4 mr-2" />
            Export CSV
          </Button>
        </div>

        {/* Filters */}
        <Card>
          <CardHeader>
            <CardTitle>Filters</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4">
              <div>
                <label className="text-sm font-medium text-gray-700 block mb-1">
                  Business ID
                </label>
                <Input
                  type="number"
                  placeholder="All"
                  value={businessId}
                  onChange={(e) => {
                    setBusinessId(e.target.value);
                    setPage(1);
                  }}
                />
              </div>
              
              <div>
                <label className="text-sm font-medium text-gray-700 block mb-1">
                  Feature
                </label>
                <Input
                  placeholder="All features"
                  value={feature}
                  onChange={(e) => {
                    setFeature(e.target.value);
                    setPage(1);
                  }}
                />
              </div>
              
              <div>
                <label className="text-sm font-medium text-gray-700 block mb-1">
                  Model
                </label>
                <Input
                  placeholder="All models"
                  value={model}
                  onChange={(e) => {
                    setModel(e.target.value);
                    setPage(1);
                  }}
                />
              </div>
              
              <div>
                <label className="text-sm font-medium text-gray-700 block mb-1">
                  Status
                </label>
                <Select
                  value={successFilter}
                  onChange={(e) => {
                    setSuccessFilter(e.target.value);
                    setPage(1);
                  }}
                >
                  <option value="all">All</option>
                  <option value="success">Success Only</option>
                  <option value="error">Errors Only</option>
                </Select>
              </div>
              
              <div>
                <label className="text-sm font-medium text-gray-700 block mb-1">
                  Request ID
                </label>
                <div className="flex gap-2">
                  <Input
                    placeholder="Search..."
                    value={searchRequestId}
                    onChange={(e) => setSearchRequestId(e.target.value)}
                  />
                  <Button size="icon" variant="outline">
                    <Search className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Results */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle>
                Results ({data?.total ? formatNumber(data.total) : 0} records)
              </CardTitle>
              <div className="text-sm text-gray-500">
                Page {data?.page || 1} of {data?.total_pages || 1}
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Timestamp</TableHead>
                    <TableHead>Business ID</TableHead>
                    <TableHead>Feature</TableHead>
                    <TableHead>Model</TableHead>
                    <TableHead>Tokens In</TableHead>
                    <TableHead>Tokens Out</TableHead>
                    <TableHead>Cost (USD)</TableHead>
                    <TableHead>Latency (ms)</TableHead>
                    <TableHead>Cached</TableHead>
                    <TableHead>Status</TableHead>
                    <TableHead>Request ID</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {data?.data?.length > 0 ? (
                    data.data.map((log: any) => (
                      <TableRow key={log.id}>
                        <TableCell className="text-xs whitespace-nowrap">
                          {formatDisplayDate(log.created_at)}
                        </TableCell>
                        <TableCell>{log.business_id || "—"}</TableCell>
                        <TableCell className="font-medium">{log.feature}</TableCell>
                        <TableCell>{log.model}</TableCell>
                        <TableCell className="text-right">{formatNumber(log.tokens_in)}</TableCell>
                        <TableCell className="text-right">{formatNumber(log.tokens_out)}</TableCell>
                        <TableCell className="text-right">{formatCurrency(log.cost_usd)}</TableCell>
                        <TableCell className="text-right">{log.latency_ms}</TableCell>
                        <TableCell>
                          {log.cached ? (
                            <span className="inline-flex items-center rounded-full bg-blue-100 px-2 py-1 text-xs font-medium text-blue-800">
                              Yes
                            </span>
                          ) : (
                            "—"
                          )}
                        </TableCell>
                        <TableCell>
                          {log.success ? (
                            <span className="inline-flex items-center rounded-full bg-green-100 px-2 py-1 text-xs font-medium text-green-800">
                              Success
                            </span>
                          ) : (
                            <span 
                              className="inline-flex items-center rounded-full bg-red-100 px-2 py-1 text-xs font-medium text-red-800 cursor-help"
                              title={log.error_message || "Unknown error"}
                            >
                              Error
                            </span>
                          )}
                        </TableCell>
                        <TableCell className="text-xs font-mono">{log.request_id?.substring(0, 8)}...</TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={11} className="text-center text-gray-500 py-8">
                        No logs found matching your filters
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </div>

            {/* Pagination */}
            {data && data.total_pages > 1 && (
              <div className="flex items-center justify-between mt-4">
                <div className="text-sm text-gray-500">
                  Showing {((data.page - 1) * pageSize) + 1} to{" "}
                  {Math.min(data.page * pageSize, data.total)} of {formatNumber(data.total)} results
                </div>
                <div className="flex items-center space-x-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handlePageChange(data.page - 1)}
                    disabled={data.page === 1 || loading}
                  >
                    <ChevronLeft className="h-4 w-4 mr-1" />
                    Previous
                  </Button>
                  <div className="text-sm text-gray-700">
                    Page {data.page} of {data.total_pages}
                  </div>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handlePageChange(data.page + 1)}
                    disabled={data.page === data.total_pages || loading}
                  >
                    Next
                    <ChevronRight className="h-4 w-4 ml-1" />
                  </Button>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
