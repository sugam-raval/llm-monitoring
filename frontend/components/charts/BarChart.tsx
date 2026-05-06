"use client";

import {
  BarChart as RechartsBarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { formatCurrency, formatNumber } from "@/lib/formatters";

interface BarChartProps {
  data: any[];
  xKey: string;
  yKeys: Array<{ key: string; name: string; color: string }>;
  formatY?: "currency" | "number";
  height?: number;
  stacked?: boolean;
}

export function BarChart({
  data,
  xKey,
  yKeys,
  formatY = "number",
  height = 300,
  stacked = false,
}: BarChartProps) {
  const formatYAxis = (value: number) => {
    if (formatY === "currency") {
      return formatCurrency(value);
    }
    return formatNumber(value);
  };

  const formatTooltip = (value: number) => {
    if (formatY === "currency") {
      return formatCurrency(value);
    }
    return formatNumber(value);
  };

  return (
    <ResponsiveContainer width="100%" height={height}>
      <RechartsBarChart data={data}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
        <XAxis
          dataKey={xKey}
          stroke="#6b7280"
          style={{ fontSize: "12px" }}
        />
        <YAxis
          stroke="#6b7280"
          style={{ fontSize: "12px" }}
          tickFormatter={formatYAxis}
        />
        <Tooltip
          formatter={formatTooltip}
          contentStyle={{
            backgroundColor: "white",
            border: "1px solid #e5e7eb",
            borderRadius: "6px",
          }}
        />
        <Legend />
        {yKeys.map((yKey) => (
          <Bar
            key={yKey.key}
            dataKey={yKey.key}
            name={yKey.name}
            fill={yKey.color}
            stackId={stacked ? "stack" : undefined}
          />
        ))}
      </RechartsBarChart>
    </ResponsiveContainer>
  );
}
