import { useNodes } from "@/hooks/use-aegis";
import { Card, CardContent, CardFooter, CardHeader } from "@/components/ui/card";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { MessageSquare, Share2, Shield } from "lucide-react";
import { motion } from "framer-motion";

export default function Peers() {
  const { data: nodes } = useNodes();

  // Filter out server nodes to show only peers
  const peers = nodes?.filter(n => n.role === 'client') || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-2">
        <h2 className="text-2xl font-bold font-display tracking-tight text-foreground">Discovered Peers</h2>
        <p className="text-muted-foreground">Nodes verified by the consensus network.</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {peers.length === 0 ? (
          <div className="col-span-full py-12 text-center border-2 border-dashed border-white/10 rounded-xl">
            <p className="text-muted-foreground">Scanning for nearby peers...</p>
          </div>
        ) : peers.map((peer, i) => (
          <motion.div
            key={peer.id}
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: i * 0.1 }}
          >
            <Card className="glass-panel group hover:shadow-primary/5 transition-all duration-300">
              <CardHeader className="flex flex-row items-center gap-4 pb-2">
                <div className="relative">
                  <Avatar className="w-12 h-12 border-2 border-primary/20 group-hover:border-primary transition-colors">
                    <AvatarFallback className="bg-primary/10 text-primary font-bold">
                      {peer.nodeId.substring(0, 2).toUpperCase()}
                    </AvatarFallback>
                  </Avatar>
                  <span className={`absolute bottom-0 right-0 w-3 h-3 rounded-full border-2 border-card ${
                    peer.status === 'online' ? 'bg-green-500' : 'bg-gray-500'
                  }`} />
                </div>
                <div className="flex-1 overflow-hidden">
                  <h3 className="font-bold truncate text-foreground">Node {peer.nodeId.substring(0, 8)}</h3>
                  <div className="flex items-center gap-1 text-xs text-muted-foreground">
                    <Shield className="w-3 h-3 text-primary" />
                    <span>Verified</span>
                  </div>
                </div>
              </CardHeader>
              <CardContent className="pt-2">
                <div className="text-xs font-mono bg-black/30 p-2 rounded border border-white/5 truncate text-muted-foreground">
                  Key: {peer.publicKey.substring(0, 24)}...
                </div>
              </CardContent>
              <CardFooter className="flex gap-2">
                <Button variant="outline" className="flex-1 hover:border-primary/50 hover:bg-primary/5">
                  <MessageSquare className="w-4 h-4 mr-2" />
                  Chat
                </Button>
                <Button variant="ghost" size="icon" className="hover:text-primary">
                  <Share2 className="w-4 h-4" />
                </Button>
              </CardFooter>
            </Card>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
