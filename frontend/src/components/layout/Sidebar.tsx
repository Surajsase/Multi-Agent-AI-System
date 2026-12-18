"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Brain, Activity, FolderGit2, Bot, Network, ServerCog, Settings, Database, Beaker, Eye, BarChart3, Factory, Clock, Store } from "lucide-react";

const navItems = [
  { name: "Dashboard", href: "/", icon: Activity },
  { name: "Projects", href: "/projects", icon: FolderGit2 },
  { name: "Agents", href: "/agents", icon: Bot },
  { name: "AI Studio", href: "/studio", icon: Brain },
  { name: "Playground", href: "/playground", icon: Beaker },
  { name: "Agent Swarms", href: "/swarms", icon: Factory },
  { name: "Memory", href: "/memory", icon: Database },
  { name: "Workflows", href: "/workflows", icon: Network },
  { name: "Marketplace", href: "/workflows/templates", icon: Store },
  { name: "Schedules", href: "/schedules", icon: Clock },
  { name: "Observability", href: "/observability", icon: Eye },
  { name: "Analytics", href: "/analytics", icon: BarChart3 },
  { name: "Settings", href: "/settings", icon: Settings },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 glass-sidebar hidden md:flex flex-col z-10">
      <div className="p-6 flex items-center space-x-3 border-b border-white/5">
        <Brain className="w-8 h-8 text-primary" />
        <h1 className="text-xl font-bold tracking-widest glow-text">NEXUS</h1>
      </div>
      <nav className="flex-1 overflow-y-auto py-6 px-4 space-y-2">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center space-x-3 p-3 rounded-lg transition-all duration-300 ${
                isActive
                  ? "bg-primary/20 text-primary border border-primary/30"
                  : "text-muted-foreground hover:bg-white/5 hover:text-foreground"
              }`}
            >
              <Icon className="w-5 h-5" />
              <span className="font-medium">{item.name}</span>
            </Link>
          );
        })}
      </nav>
      <div className="p-4 border-t border-white/5">
        <div className="glass-card px-4 py-3 rounded-xl flex items-center space-x-3 border-emerald-500/30">
          <span className="relative flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
          </span>
          <span className="text-sm font-medium text-emerald-400">System Online</span>
        </div>
      </div>
    </aside>
  );
}
