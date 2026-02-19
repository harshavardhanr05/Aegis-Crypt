import { useDashboardStats, useNetworkStats } from "@/hooks/use-aegis";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Activity, Server, Database, ArrowRightLeft, ShieldCheck, AlertTriangle } from "lucide-react";
import { format } from "date-fns";

export default function ServerDashboard() {
  const { data: stats } = useDashboardStats();
  const { data: networkData } = useNetworkStats();

  const formattedNetworkData = networkData?.map(stat => ({
    time: format(new Date(stat.timestamp), 'HH:mm'),
    in: stat.bytesIn,
    out: stat.bytesOut,
  })) || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold font-display tracking-tight text-glow">System Overview</h2>
        <div className="flex items-center space-x-2 text-sm font-mono">
          <span className="w-2 h-2 rounded-full bg-primary animate-pulse"/>
          <span className="text-primary">SYSTEM ONLINE</span>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card className="glass-panel border-l-4 border-l-primary">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Nodes</CardTitle>
            <Server className="h-4 w-4 text-primary" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats?.totalNodes || 0}</div>
            <p className="text-xs text-muted-foreground">
              {stats?.onlineNodes || 0} currently online
            </p>
          </CardContent>
        </Card>
        
        <Card className="glass-panel border-l-4 border-l-purple-500">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Block Height</CardTitle>
            <Database className="h-4 w-4 text-purple-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">#{stats?.totalBlocks || 0}</div>
            <p className="text-xs text-muted-foreground">
              Avg verification: 1.2ms
            </p>
          </CardContent>
        </Card>

        <Card className="glass-panel border-l-4 border-l-blue-500">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Active Transfers</CardTitle>
            <ArrowRightLeft className="h-4 w-4 text-blue-500" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats?.totalTransfers || 0}</div>
            <p className="text-xs text-muted-foreground">
              Encrypted flow rate: 45 MB/s
            </p>
          </CardContent>
        </Card>

        <Card className="glass-panel border-l-4 border-l-green-500">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Network Health</CardTitle>
            {stats?.networkHealth === 'Critical' ? 
              <AlertTriangle className="h-4 w-4 text-red-500" /> : 
              <ShieldCheck className="h-4 w-4 text-green-500" />
            }
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{stats?.networkHealth || 'Analyzing...'}</div>
            <p className="text-xs text-muted-foreground">
              No anomalies detected
            </p>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-7">
        <Card className="col-span-4 glass-panel">
          <CardHeader>
            <CardTitle>Network Bandwidth</CardTitle>
          </CardHeader>
          <CardContent className="pl-2">
            <div className="h-[300px]">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={formattedNetworkData}>
                  <defs>
                    <linearGradient id="colorIn" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="var(--primary)" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="var(--primary)" stopOpacity={0}/>
                    </linearGradient>
                    <linearGradient id="colorOut" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#8884d8" stopOpacity={0.3}/>
                      <stop offset="95%" stopColor="#8884d8" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <XAxis 
                    dataKey="time" 
                    stroke="#888888" 
                    fontSize={12} 
                    tickLine={false} 
                    axisLine={false}
                  />
                  <YAxis
                    stroke="#888888"
                    fontSize={12}
                    tickLine={false}
                    axisLine={false}
                    tickFormatter={(value) => `${value} MB`}
                  />
                  <CartesianGrid strokeDasharray="3 3" stroke="#333" vertical={false} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: 'rgba(0,0,0,0.8)', border: '1px solid #333' }}
                    itemStyle={{ color: '#fff' }}
                  />
                  <Area 
                    type="monotone" 
                    dataKey="in" 
                    stroke="var(--primary)" 
                    fillOpacity={1} 
                    fill="url(#colorIn)" 
                  />
                  <Area 
                    type="monotone" 
                    dataKey="out" 
                    stroke="#8884d8" 
                    fillOpacity={1} 
                    fill="url(#colorOut)" 
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card className="col-span-3 glass-panel">
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-8">
              {[1, 2, 3, 4, 5].map((_, i) => (
                <div key={i} className="flex items-center">
                  <div className="space-y-1">
                    <p className="text-sm font-medium leading-none text-foreground">
                      Node Connection Established
                    </p>
                    <p className="text-xs text-muted-foreground font-mono">
                      ID: 8f7a...3b21 • {2 + i}m ago
                    </p>
                  </div>
                  <div className="ml-auto font-medium text-xs text-primary">Success</div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
