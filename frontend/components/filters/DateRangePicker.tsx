"use client";

import { useState } from "react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import {
  DateRange,
  DatePreset,
  getDateRangeFromPreset,
  formatDateForApi,
} from "@/lib/formatters";
import { format } from "date-fns";

interface DateRangePickerProps {
  value: DateRange;
  onChange: (range: DateRange) => void;
}

export function DateRangePicker({ value, onChange }: DateRangePickerProps) {
  const [preset, setPreset] = useState<DatePreset>("30d");
  const [showCustom, setShowCustom] = useState(false);

  const handlePresetChange = (newPreset: DatePreset) => {
    setPreset(newPreset);
    if (newPreset === "custom") {
      setShowCustom(true);
    } else {
      setShowCustom(false);
      const range = getDateRangeFromPreset(newPreset);
      onChange(range);
    }
  };

  const handleCustomDateChange = (type: "start" | "end", value: string) => {
    const newDate = new Date(value);
    if (type === "start") {
      onChange({ start: newDate, end: value.end });
    } else {
      onChange({ start: value.start, end: newDate });
    }
  };

  return (
    <div className="flex items-center space-x-2">
      <div className="flex rounded-lg border border-gray-300">
        {(["24h", "7d", "30d", "custom"] as DatePreset[]).map((p) => (
          <button
            key={p}
            onClick={() => handlePresetChange(p)}
            className={cn(
              "px-3 py-1.5 text-sm font-medium transition-colors",
              preset === p
                ? "bg-blue-600 text-white"
                : "bg-white text-gray-700 hover:bg-gray-50",
              p === "24h" && "rounded-l-lg",
              p === "custom" && "rounded-r-lg"
            )}
          >
            {p === "24h" && "Last 24h"}
            {p === "7d" && "Last 7d"}
            {p === "30d" && "Last 30d"}
            {p === "custom" && "Custom"}
          </button>
        ))}
      </div>

      {showCustom && (
        <div className="flex items-center space-x-2">
          <Input
            type="datetime-local"
            value={format(value.start, "yyyy-MM-dd'T'HH:mm")}
            onChange={(e) => handleCustomDateChange("start", e.target.value)}
            className="w-48"
          />
          <span className="text-gray-500">to</span>
          <Input
            type="datetime-local"
            value={format(value.end, "yyyy-MM-dd'T'HH:mm")}
            onChange={(e) => handleCustomDateChange("end", e.target.value)}
            className="w-48"
          />
        </div>
      )}
    </div>
  );
}

function cn(...classes: (string | boolean | undefined)[]) {
  return classes.filter(Boolean).join(" ");
}
