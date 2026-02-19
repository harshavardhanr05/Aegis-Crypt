import { Link, useLocation } from "wouter";
import { Shield, LayoutDashboard, Server, Activity, FileText, Blocks, Users, Lock, Menu, X } from "lucide-react";
import { useState } from "react";
import { cn } from "@/lib/utils";
import { motion } from "framer-motion";

export function LayoutShell({ children }: { children: React.ReactNode }) {
  const [location] = useLocation();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  const isAdmin = location.startsWith("/server");

  const adminNav = [
    { icon: LayoutDashboard, label: "Overview", href: "/server" },
    { icon: Server, label: "Nodes", href: "/server/nodes" },
    { icon: Activity, label: "Traffic", href: "/server/traffic" },
    { icon: Blocks, label: "Blockchain", href: "/server/blockchain" },
  ];

  const clientNav = [
    { icon: Shield, label: "My Shield", href: "/" },
    { icon: Users, label: "Peers", href: "/peers" },
    { icon: FileText, label: "Transfers", href: "/transfers" },
    { icon: Lock, label: "Encrypted Chat", href: "/chat" },
  ];

  const navItems = isAdmin ? adminNav : clientNav;

  return (
    <div className="min-h-screen flex bg-background text-foreground overflow-hidden font-sans">
      {/* Mobile Menu Overlay */}
      {isMobileMenuOpen && (
        <div className="fixed inset-0 z-50 bg-background/80 backdrop-blur-sm lg:hidden" onClick={() => setIsMobileMenuOpen(false)} />
      )}

      {/* Sidebar */}
      <aside className={cn(
        "fixed lg:static inset-y-0 left-0 z-50 w-64 bg-card border-r border-border transform transition-transform duration-300 ease-in-out lg:translate-x-0 flex flex-col",
        isMobileMenuOpen ? "translate-x-0" : "-translate-x-full"
      )}>
        <div className="h-16 flex items-center px-6 border-b border-border">
          <Shield className="w-8 h-8 text-primary animate-pulse" />
          <span className="ml-3 font-display font-bold text-xl tracking-wider text-glow">AEGIS<span className="text-primary">CRYPT</span></span>
        </div>

        <nav className="flex-1 px-4 py-6 space-y-1">
          {navItems.map((item) => (
            <Link key={item.href} href={item.href}>
              <div
                className={cn(
                  "flex items-center px-4 py-3 rounded-lg text-sm font-medium transition-all duration-200 group cursor-pointer",
                  location === item.href
                    ? "bg-primary/10 text-primary border border-primary/20 shadow-[0_0_15px_rgba(0,255,255,0.1)]"
                    : "text-muted-foreground hover:bg-white/5 hover:text-foreground"
                )}
                onClick={() => setIsMobileMenuOpen(false)}
              >
                <item.icon className={cn(
                  "w-5 h-5 mr-3 transition-colors",
                  location === item.href ? "text-primary" : "text-muted-foreground group-hover:text-foreground"
                )} />
                {item.label}
              </div>
            </Link>
          ))}
        </nav>

        <div className="p-4 border-t border-border bg-black/20">
          <div className="flex items-center justify-between px-2">
            <span className="text-xs font-mono text-muted-foreground">MODE</span>
            <Link href={isAdmin ? "/" : "/server"}>
              <button className="text-xs px-2 py-1 rounded bg-white/5 hover:bg-primary/20 text-primary transition-colors border border-primary/10">
                Switch to {isAdmin ? "Client" : "Server"}
              </button>
            </Link>
          </div>
          <div className="mt-2 flex items-center px-2">
            <div className={`w-2 h-2 rounded-full mr-2 ${isAdmin ? 'bg-orange-500 shadow-[0_0_8px_rgba(249,115,22,0.6)]' : 'bg-primary shadow-[0_0_8px_rgba(0,255,255,0.6)]'}`} />
            <span className="text-xs font-medium text-muted-foreground uppercase tracking-widest">
              {isAdmin ? "Admin Console" : "Secure Node"}
            </span>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col min-w-0 overflow-hidden bg-grid-pattern relative">
        <div className="absolute inset-0 bg-gradient-to-b from-background via-transparent to-background pointer-events-none" />
        
        {/* Header */}
        <header className="h-16 flex items-center justify-between px-4 lg:px-8 border-b border-border bg-background/50 backdrop-blur-md sticky top-0 z-40">
          <button 
            className="lg:hidden p-2 -ml-2 text-muted-foreground hover:text-foreground"
            onClick={() => setIsMobileMenuOpen(true)}
          >
            <Menu className="w-6 h-6" />
          </button>
          
          <div className="flex-1 lg:ml-0 ml-4">
            <h1 className="text-lg font-display font-semibold text-foreground">
              {navItems.find(i => i.href === location)?.label || "Dashboard"}
            </h1>
          </div>

          <div className="flex items-center space-x-4">
            <div className="hidden md:flex items-center text-xs font-mono text-muted-foreground">
              <Activity className="w-4 h-4 mr-2 text-green-500" />
              <span>Net: Optimal</span>
            </div>
            <div className="w-px h-6 bg-border hidden md:block" />
            <div className="flex items-center space-x-2">
              <div className="w-8 h-8 rounded-full bg-primary/20 flex items-center justify-center border border-primary/30 text-primary font-bold text-xs">
                AC
              </div>
            </div>
          </div>
        </header>

        {/* Scroll Area */}
        <div className="flex-1 overflow-auto p-4 lg:p-8 relative z-0">
          <motion.div
            key={location}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
            className="max-w-7xl mx-auto space-y-6"
          >
            {children}
          </motion.div>
        </div>
      </main>
    </div>
  );
}
