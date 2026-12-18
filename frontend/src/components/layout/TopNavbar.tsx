"use client";

import { useRouter } from "next/navigation";
import { Bell, Menu, Search, User } from "lucide-react";
import Cookies from "js-cookie";
import { useAuthStore } from "@/lib/store/auth";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
  DropdownMenuGroup,
} from "@/components/ui/dropdown-menu";
import { Sheet, SheetContent, SheetTrigger } from "@/components/ui/sheet";
import { Sidebar } from "./Sidebar"; // Mobile version

export function TopNavbar() {
  const router = useRouter();
  const { user, logout } = useAuthStore();

  const handleLogout = () => {
    Cookies.remove("nexus_auth_token");
    logout();
    router.push("/login");
    router.refresh();
  };

  return (
    <header className="h-16 glass-navbar flex items-center justify-between px-6 z-20">
      <div className="flex items-center flex-1">
        <Sheet>
          <SheetTrigger render={<Button variant="ghost" size="icon" className="md:hidden mr-2" />}>
            <Menu className="w-5 h-5" />
          </SheetTrigger>
          <SheetContent side="left" className="p-0 border-r border-white/10 w-64">
            <Sidebar />
          </SheetContent>
        </Sheet>
        
        <div className="max-w-md w-full hidden sm:flex items-center relative">
          <Search className="w-4 h-4 absolute left-3 text-muted-foreground" />
          <Input 
            type="text" 
            placeholder="Search agents, workflows..." 
            className="w-full pl-9 bg-black/40 border-white/10 focus-visible:ring-primary h-9"
          />
        </div>
      </div>

      <div className="flex items-center space-x-4">
        <Button variant="ghost" size="icon" className="relative hover:bg-white/5">
          <Bell className="w-5 h-5 text-muted-foreground" />
          <span className="absolute top-2 right-2 w-2 h-2 bg-primary rounded-full animate-pulse" />
        </Button>

        <DropdownMenu>
          <DropdownMenuTrigger render={<Button variant="ghost" size="icon" className="rounded-full bg-primary/20 hover:bg-primary/30 border border-primary/50" />}>
            <User className="w-5 h-5 text-primary" />
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end" className="w-56 bg-card border-white/10">
            <DropdownMenuGroup>
              <DropdownMenuLabel>{user ? user.name : "Guest User"}</DropdownMenuLabel>
            </DropdownMenuGroup>
            <DropdownMenuSeparator className="bg-white/10" />
            <DropdownMenuItem className="focus:bg-white/5 cursor-pointer">Profile</DropdownMenuItem>
            <DropdownMenuItem className="focus:bg-white/5 cursor-pointer">Billing</DropdownMenuItem>
            <DropdownMenuItem className="focus:bg-white/5 cursor-pointer" onClick={() => router.push("/settings")}>Settings</DropdownMenuItem>
            <DropdownMenuSeparator className="bg-white/10" />
            <DropdownMenuItem onClick={handleLogout} className="focus:bg-destructive focus:text-destructive text-destructive cursor-pointer">
              Log out
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}
