import { useBlocks, useVerifyBlockChain } from "@/hooks/use-aegis";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { ShieldCheck, Loader2, GitCommit, Database } from "lucide-react";
import { format } from "date-fns";
import { motion } from "framer-motion";

export default function ServerBlockchain() {
  const { data: blocks, isLoading } = useBlocks();
  const verifyMutation = useVerifyBlockChain();

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold font-display tracking-tight">Ledger Explorer</h2>
          <p className="text-muted-foreground text-sm">Immutable record of all network events.</p>
        </div>
        <Button 
          onClick={() => verifyMutation.mutate()} 
          disabled={verifyMutation.isPending}
          className="bg-primary text-primary-foreground hover:bg-primary/90 font-semibold"
        >
          {verifyMutation.isPending ? (
            <Loader2 className="w-4 h-4 mr-2 animate-spin" />
          ) : (
            <ShieldCheck className="w-4 h-4 mr-2" />
          )}
          Verify Integrity
        </Button>
      </div>

      <div className="relative">
        <div className="absolute left-6 top-0 bottom-0 w-px bg-gradient-to-b from-primary/50 via-primary/20 to-transparent" />
        
        <div className="space-y-6 pl-0">
          {isLoading ? (
            <div className="text-center py-12 text-muted-foreground">Syncing blocks...</div>
          ) : blocks?.map((block, i) => (
            <motion.div
              key={block.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: i * 0.1 }}
              className="relative pl-12"
            >
              {/* Timeline Connector */}
              <div className="absolute left-[21px] top-6 w-3 h-3 rounded-full bg-background border-2 border-primary z-10" />
              
              <Card className="glass-panel overflow-hidden border-l-2 border-l-primary/30 hover:border-l-primary transition-all group">
                <CardContent className="p-4">
                  <div className="flex flex-col md:flex-row gap-4 justify-between items-start md:items-center mb-4">
                    <div className="flex items-center gap-3">
                      <div className="p-2 rounded bg-primary/10 text-primary">
                        <Database className="w-5 h-5" />
                      </div>
                      <div>
                        <h3 className="font-mono text-lg font-bold">Block #{block.blockIndex}</h3>
                        <p className="text-xs text-muted-foreground font-mono">{format(new Date(block.timestamp), "yyyy-MM-dd HH:mm:ss.SSS")}</p>
                      </div>
                    </div>
                    <div className="font-mono text-xs bg-black/40 px-3 py-1 rounded text-primary/70 border border-primary/10">
                      {block.blockHash.substring(0, 24)}...
                    </div>
                  </div>
                  
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs font-mono bg-black/20 p-3 rounded-lg border border-white/5">
                    <div>
                      <span className="text-muted-foreground block mb-1">Previous Hash</span>
                      <span className="text-white/60 break-all">{block.previousHash.substring(0, 20)}...</span>
                    </div>
                    <div>
                      <span className="text-muted-foreground block mb-1">Signer Public Key</span>
                      <span className="text-white/60 break-all">{block.publicKey.substring(0, 20)}...</span>
                    </div>
                    <div className="md:col-span-2">
                      <span className="text-muted-foreground block mb-1">Signature</span>
                      <span className="text-primary/40 break-all">{block.signature.substring(0, 60)}...</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </motion.div>
          ))}
        </div>
      </div>
    </div>
  );
}
