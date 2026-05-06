"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import {
  LayoutDashboard,
  DollarSign,
  BarChart3,
  Layers,
  Building2,
  FileText,
  CreditCard,
} from "lucide-react";

const navigation = [
  {
    name: "Overview",
    href: "/",
    icon: LayoutDashboard,
  },
  {
    name: "Cost Analysis",
    href: "/cost",
    icon: DollarSign,
  },
  {
    name: "Usage Analytics",
    href: "/usage",
    icon: BarChart3,
  },
  {
    name: "Features",
    href: "/features",
    icon: Layers,
  },
  {
    name: "Businesses",
    href: "/businesses",
    icon: Building2,
  },
  {
    name: "LLM Logs",
    href: "/logs",
    icon: FileText,
  },
  {
    name: "Credits",
    href: "/credits",
    icon: CreditCard,
  },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <div className="flex h-full w-64 flex-col bg-gray-900 text-white">
      <div className="flex h-16 items-center justify-center border-b border-gray-800 px-6">
        <h1 className="text-xl font-bold">LLM Monitor</h1>
      </div>
      <nav className="flex-1 space-y-1 px-3 py-4">
        {navigation.map((item) => {
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                "group flex items-center rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-gray-800 text-white"
                  : "text-gray-300 hover:bg-gray-800 hover:text-white"
              )}
            >
              <item.icon className="mr-3 h-5 w-5 flex-shrink-0" />
              {item.name}
            </Link>
          );
        })}
      </nav>
      <div className="border-t border-gray-800 p-4">
        <p className="text-xs text-gray-400">
          LLM Monitoring System v1.0
        </p>
      </div>
    </div>
  );
}
