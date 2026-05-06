"use client";

import { useState, useEffect } from "react";
import { useEnvironment } from "@/lib/contexts/EnvironmentContext";
import { Select } from "@/components/ui/select";
import { Button } from "@/components/ui/button";
import { RefreshCw } from "lucide-react";

interface TopBarProps {
  onRefresh?: () => void;
  refreshing?: boolean;
  lastUpdated?: Date;
}

export function TopBar({ onRefresh, refreshing = false, lastUpdated }: TopBarProps) {
  const { environment, setEnvironment, isLoading } = useEnvironment();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const handleEnvironmentChange = async (e: React.ChangeEvent<HTMLSelectElement>) => {
    const newEnv = e.target.value as "uat" | "staging" | "prod";
    try {
      await setEnvironment(newEnv);
      if (onRefresh) {
        onRefresh();
      }
    } catch (error) {
      console.error("Failed to switch environment:", error);
    }
  };

  if (!mounted) {
    return null;
  }

  return (
    <div className="flex h-16 items-center justify-between border-b border-gray-200 bg-white px-6">
      <div className="flex items-center space-x-4">
        <div className="flex items-center space-x-2">
          <label htmlFor="environment" className="text-sm font-medium text-gray-700">
            Environment:
          </label>
          <Select
            id="environment"
            value={environment}
            onChange={handleEnvironmentChange}
            disabled={isLoading}
            className="w-32"
          >
            <option value="uat">UAT</option>
            <option value="staging">Staging</option>
            <option value="prod">Production</option>
          </Select>
        </div>
        {isLoading && (
          <span className="text-xs text-gray-500">Switching...</span>
        )}
      </div>

      <div className="flex items-center space-x-4">
        {lastUpdated && (
          <span className="text-xs text-gray-500">
            Last updated: {lastUpdated.toLocaleTimeString()}
          </span>
        )}
        {onRefresh && (
          <Button
            variant="outline"
            size="sm"
            onClick={onRefresh}
            disabled={refreshing}
          >
            <RefreshCw
              className={cn("h-4 w-4 mr-2", refreshing && "animate-spin")}
            />
            Refresh
          </Button>
        )}
      </div>
    </div>
  );
}

function cn(...classes: (string | boolean | undefined)[]) {
  return classes.filter(Boolean).join(" ");
}
