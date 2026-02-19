import { Switch, Route, useLocation } from "wouter";
import { queryClient } from "./lib/queryClient";
import { QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import { LayoutShell } from "@/components/layout-shell";
import NotFound from "@/pages/not-found";

// Client Pages
import ClientHome from "@/pages/client-home";
import Peers from "@/pages/peers";

// Server Pages
import ServerDashboard from "@/pages/server-dashboard";
import ServerNodes from "@/pages/server-nodes";
import ServerBlockchain from "@/pages/server-blockchain";

function Router() {
  const [location] = useLocation();

  return (
    <LayoutShell>
      <Switch>
        {/* Client Routes */}
        <Route path="/" component={ClientHome} />
        <Route path="/peers" component={Peers} />
        <Route path="/transfers" component={() => <div className="p-12 text-center text-muted-foreground border-2 border-dashed border-white/10 rounded-xl">Transfer Module Loading...</div>} />
        <Route path="/chat" component={() => <div className="p-12 text-center text-muted-foreground border-2 border-dashed border-white/10 rounded-xl">Secure Chat Module Loading...</div>} />

        {/* Server Routes */}
        <Route path="/server" component={ServerDashboard} />
        <Route path="/server/nodes" component={ServerNodes} />
        <Route path="/server/traffic" component={ServerDashboard} /> {/* Reusing Dashboard for now */}
        <Route path="/server/blockchain" component={ServerBlockchain} />

        <Route component={NotFound} />
      </Switch>
    </LayoutShell>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <TooltipProvider>
        <Toaster />
        <Router />
      </TooltipProvider>
    </QueryClientProvider>
  );
}

export default App;
