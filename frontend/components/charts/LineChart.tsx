"use client";

import {
  LineChart as RechartsLineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { formatCurrency, formatNumber } from "@/lib/formatters";

interface LineChartProps {
  data: any[];
  xKey: string;
  yKeys: Array<{ key: string; name: string; color: string }>;
  formatY?: "currency" | "number";
  height?: number;
}

export function LineChart({ data, xKey, yKeys, formatY = "number", height = 300 }: LineChartProps) {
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
      <RechartsLineChart data={data}>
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
          <Line
            key={yKey.key}
            type="monotone"
            dataKey={yKey.key}
            name={yKey.name}
            stroke={yKey.color}
            strokeWidth={2}
            dot={false}
          />
        ))}
      </RechartsLineChart>
    </ResponsiveContainer>
  );
}
