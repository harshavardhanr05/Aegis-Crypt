import { motion } from "framer-motion";

export function QuantumShield({ status = "active" }: { status?: "active" | "inactive" | "warning" }) {
  const isProtected = status === "active";
  
  return (
    <div className="relative w-64 h-64 mx-auto flex items-center justify-center">
      {/* Outer Glow Ring */}
      <motion.div
        animate={{ 
          scale: isProtected ? [1, 1.1, 1] : 1,
          opacity: isProtected ? [0.3, 0.6, 0.3] : 0.1
        }}
        transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
        className="absolute inset-0 rounded-full bg-primary/20 blur-2xl"
      />

      {/* Rotating Rings */}
      <motion.div
        animate={{ rotate: 360 }}
        transition={{ duration: 10, repeat: Infinity, ease: "linear" }}
        className="absolute inset-4 rounded-full border-2 border-primary/30 border-dashed"
      />
      
      <motion.div
        animate={{ rotate: -360 }}
        transition={{ duration: 15, repeat: Infinity, ease: "linear" }}
        className="absolute inset-8 rounded-full border border-primary/20"
      />

      {/* Core Shield */}
      <motion.div
        className="relative z-10 flex flex-col items-center justify-center"
        initial={{ scale: 0.8, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 0.5 }}
      >
        <div className="w-32 h-32 rounded-full bg-gradient-to-br from-primary/20 to-primary/5 border border-primary/50 flex items-center justify-center backdrop-blur-sm shadow-[0_0_30px_rgba(0,255,255,0.2)]">
          <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.5"
            strokeLinecap="round"
            strokeLinejoin="round"
            className={`w-16 h-16 ${isProtected ? 'text-primary drop-shadow-[0_0_10px_rgba(0,255,255,0.8)]' : 'text-muted-foreground'}`}
          >
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
            {isProtected && <path d="m9 12 2 2 4-4" className="stroke-[3px]" />}
          </svg>
        </div>
        
        <div className="mt-6 text-center">
          <h2 className="text-2xl font-display font-bold text-foreground">
            {isProtected ? "PROTECTED" : "VULNERABLE"}
          </h2>
          <p className="text-sm font-mono text-primary/80 mt-1">
            {isProtected ? "QUANTUM ENCRYPTION ACTIVE" : "CONNECTION UNSECURED"}
          </p>
        </div>
      </motion.div>
    </div>
  );
}
