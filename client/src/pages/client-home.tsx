import { QuantumShield } from "@/components/quantum-shield";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Shield, Radio, Lock, Activity, Wifi } from "lucide-react";
import { motion } from "framer-motion";

export default function ClientHome() {
  return (
    <div className="space-y-8 py-10">
      <div className="flex flex-col items-center justify-center min-h-[400px] relative overflow-hidden rounded-3xl bg-card border border-primary/10 bg-[url('https://pixabay.com/get/gf03cc0da23ff441cd3803bc72debea3bdb12391296bf9d7970b3b433e57ad0b721d887a71e1e41f14945065cca9702ba8419e3007226383076ce90da5aa759c7_1280.jpg')] bg-cover bg-center">
        <div className="absolute inset-0 bg-background/90 backdrop-blur-sm" />
        
        <div className="relative z-10 w-full max-w-2xl mx-auto p-6">
          <QuantumShield status="active" />
          
          <div className="flex justify-center mt-8 gap-4">
            <Button size="lg" className="bg-primary text-primary-foreground hover:bg-primary/90 font-bold px-8 shadow-[0_0_20px_rgba(0,255,255,0.3)]">
              RUN DIAGNOSTIC
            </Button>
            <Button size="lg" variant="outline" className="border-primary/50 text-primary hover:bg-primary/10">
              CONFIGURE KEYS
            </Button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { icon: Wifi, label: "Connection", value: "Tunnelled (AES-256)", color: "text-emerald-400" },
          { icon: Lock, label: "Encryption", value: "ML-KEM-768", color: "text-primary" },
          { icon: Activity, label: "Latency", value: "24ms", color: "text-yellow-400" },
          { icon: Radio, label: "Relay Node", value: "Alpha-Centauri-01", color: "text-blue-400" },
        ].map((stat, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
          >
            <Card className="bg-card/50 border-white/5 hover:border-primary/30 transition-colors duration-300">
              <CardContent className="p-6 flex items-center space-x-4">
                <div className={`p-3 rounded-xl bg-white/5 ${stat.color}`}>
                  <stat.icon className="w-6 h-6" />
                </div>
                <div>
                  <p className="text-sm font-medium text-muted-foreground">{stat.label}</p>
                  <p className="text-lg font-bold font-display text-foreground">{stat.value}</p>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
