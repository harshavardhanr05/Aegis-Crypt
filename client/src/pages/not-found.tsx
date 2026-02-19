import { Card, CardContent } from "@/components/ui/card";
import { AlertTriangle } from "lucide-react";
import { Link } from "wouter";
import { Button } from "@/components/ui/button";

export default function NotFound() {
  return (
    <div className="min-h-screen w-full flex items-center justify-center bg-background p-4">
      <Card className="w-full max-w-md bg-card/50 backdrop-blur border-white/10">
        <CardContent className="pt-6 flex flex-col items-center text-center">
          <div className="mb-4 rounded-full bg-orange-500/10 p-3">
            <AlertTriangle className="h-6 w-6 text-orange-500" />
          </div>
          <h1 className="text-2xl font-bold text-foreground mb-2">404 Not Found</h1>
          <p className="text-muted-foreground mb-4">
            The requested resource could not be located in the secure network.
          </p>
          <Link href="/">
            <Button className="w-full">Return to Safety</Button>
          </Link>
        </CardContent>
      </Card>
    </div>
  );
}
