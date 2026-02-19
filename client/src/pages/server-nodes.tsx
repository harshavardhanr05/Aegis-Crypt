import { useNodes } from "@/hooks/use-aegis";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Search, MoreVertical, Terminal } from "lucide-react";
import { format } from "date-fns";

export default function ServerNodes() {
  const { data: nodes, isLoading } = useNodes();

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row gap-4 md:items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold font-display tracking-tight">Node Registry</h2>
          <p className="text-muted-foreground text-sm">Manage authenticated endpoints and relays.</p>
        </div>
        <div className="relative w-full md:w-64">
          <Search className="absolute left-3 top-3 h-4 w-4 text-muted-foreground" />
          <Input placeholder="Search node ID or IP..." className="pl-9 bg-card/50 border-white/10 focus:border-primary/50" />
        </div>
      </div>

      <Card className="glass-panel">
        <CardContent className="p-0">
          <Table>
            <TableHeader>
              <TableRow className="border-white/5 hover:bg-white/5">
                <TableHead className="w-[100px]">Status</TableHead>
                <TableHead>Node ID</TableHead>
                <TableHead>IP Address</TableHead>
                <TableHead>Role</TableHead>
                <TableHead>Public Key (ML-KEM)</TableHead>
                <TableHead className="text-right">Last Seen</TableHead>
                <TableHead className="w-[50px]"></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {isLoading ? (
                <TableRow>
                  <TableCell colSpan={7} className="text-center py-8 text-muted-foreground">
                    Scanning network topology...
                  </TableCell>
                </TableRow>
              ) : nodes?.map((node) => (
                <TableRow key={node.id} className="border-white/5 hover:bg-white/5">
                  <TableCell>
                    <Badge variant="outline" className={`
                      ${node.status === 'online' ? 'border-green-500/50 text-green-500 bg-green-500/10' : 
                        node.status === 'offline' ? 'border-red-500/50 text-red-500 bg-red-500/10' : 
                        'border-yellow-500/50 text-yellow-500 bg-yellow-500/10'}
                    `}>
                      {node.status}
                    </Badge>
                  </TableCell>
                  <TableCell className="font-mono text-xs text-primary">{node.nodeId.substring(0, 8)}...</TableCell>
                  <TableCell className="font-mono text-xs">{node.ipAddress || "Unknown"}</TableCell>
                  <TableCell className="uppercase text-xs font-bold tracking-wider">{node.role}</TableCell>
                  <TableCell className="font-mono text-xs text-muted-foreground truncate max-w-[150px]">
                    {node.publicKey.substring(0, 16)}...
                  </TableCell>
                  <TableCell className="text-right font-mono text-xs text-muted-foreground">
                    {node.lastSeen ? format(new Date(node.lastSeen), 'PP HH:mm:ss') : '-'}
                  </TableCell>
                  <TableCell>
                    <button className="p-2 hover:bg-white/10 rounded-full transition-colors">
                      <MoreVertical className="w-4 h-4 text-muted-foreground" />
                    </button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
      
      <div className="p-4 rounded-lg bg-black border border-white/10 font-mono text-xs text-muted-foreground">
        <div className="flex items-center gap-2 mb-2 text-primary">
          <Terminal className="w-4 h-4" />
          <span>System Log</span>
        </div>
        <p>[INFO] Node registry sync completed in 24ms.</p>
        <p>[INFO] Verifying signatures for 3 active sessions.</p>
        <p>[WARN] Node 8f7a...3b21 latency spike detected (142ms).</p>
      </div>
    </div>
  );
}
