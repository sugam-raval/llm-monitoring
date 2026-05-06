"use client";

import {
  PieChart as RechartsPieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { formatCurrency, formatNumber } from "@/lib/formatters";

interface PieChartProps {
  data: Array<{ name: string; value: number }>;
  formatValue?: "currency" | "number";
  height?: number;
  colors?: string[];
}

const DEFAULT_COLORS = [
  "#3b82f6",
  "#10b981",
  "#f59e0b",
  "#ef4444",
  "#8b5cf6",
  "#ec4899",
  "#06b6d4",
  "#84cc16",
];

export function PieChart({
  data,
  formatValue = "number",
  height = 300,
  colors = DEFAULT_COLORS,
}: PieChartProps) {
  const formatTooltip = (value: number) => {
    if (formatValue === "currency") {
      return formatCurrency(value);
    }
    return formatNumber(value);
  };

  return (
    <ResponsiveContainer width="100%" height={height}>
      <RechartsPieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          labelLine={false}
          label={(entry) => entry.name}
          outerRadius={80}
          fill="#8884d8"
          dataKey="value"
        >
          {data.map((entry, index) => (
            <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
          ))}
        </Pie>
        <Tooltip formatter={formatTooltip} />
        <Legend />
      </RechartsPieChart>
    </ResponsiveContainer>
  );
}
