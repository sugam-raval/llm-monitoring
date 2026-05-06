"use client";

import { Select } from "@/components/ui/select";

interface BusinessFilterProps {
  value: number | null;
  onChange: (businessId: number | null) => void;
  businesses: Array<{ id: number; name?: string }>;
}

export function BusinessFilter({ value, onChange, businesses }: BusinessFilterProps) {
  return (
    <div className="flex items-center space-x-2">
      <label htmlFor="business-filter" className="text-sm font-medium text-gray-700">
        Business:
      </label>
      <Select
        id="business-filter"
        value={value?.toString() || "all"}
        onChange={(e) => {
          const val = e.target.value;
          onChange(val === "all" ? null : parseInt(val, 10));
        }}
        className="w-48"
      >
        <option value="all">All Businesses</option>
        {businesses.map((business) => (
          <option key={business.id} value={business.id}>
            Business {business.id}
          </option>
        ))}
      </Select>
    </div>
  );
}
