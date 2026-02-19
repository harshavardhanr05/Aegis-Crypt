import { pgTable, text, serial, integer, boolean, timestamp, jsonb, bigint } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod";

// === TABLE DEFINITIONS ===

export const nodes = pgTable("nodes", {
  id: serial("id").primaryKey(),
  nodeId: text("node_id").notNull().unique(), // e.g., UUID or specific format
  publicKey: text("public_key").notNull(), // Base64 encoded ML-KEM-768 public key
  status: text("status").notNull(), // 'online', 'offline', 'revoked'
  ipAddress: text("ip_address"),
  role: text("role").notNull().default('client'), // 'client' or 'server'
  connectedAt: timestamp("connected_at"),
  lastSeen: timestamp("last_seen").defaultNow(),
});

export const blocks = pgTable("blocks", {
  id: serial("id").primaryKey(),
  blockIndex: integer("block_index").notNull().unique(),
  timestamp: timestamp("timestamp").notNull().defaultNow(),
  previousHash: text("previous_hash").notNull(),
  nodeId: text("node_id").notNull(),
  publicKey: text("public_key").notNull(),
  signature: text("signature").notNull(),
  blockHash: text("block_hash").notNull().unique(),
});

export const transfers = pgTable("transfers", {
  id: serial("id").primaryKey(),
  sourceNodeId: text("source_node_id").notNull(),
  destNodeId: text("dest_node_id").notNull(),
  fileName: text("file_name").notNull(),
  fileSize: bigint("file_size", { mode: 'number' }).notNull(),
  transferredBytes: bigint("transferred_bytes", { mode: 'number' }).notNull().default(0),
  status: text("status").notNull(), // 'pending', 'transferring', 'completed', 'failed'
  startedAt: timestamp("started_at").defaultNow(),
  completedAt: timestamp("completed_at"),
});

export const messages = pgTable("messages", {
  id: serial("id").primaryKey(),
  senderNodeId: text("sender_node_id").notNull(),
  recipientNodeId: text("recipient_node_id"), // null if broadcast
  encryptedContent: text("encrypted_content").notNull(), // Simulated encrypted blob
  timestamp: timestamp("timestamp").defaultNow(),
});

export const networkStats = pgTable("network_stats", {
  id: serial("id").primaryKey(),
  timestamp: timestamp("timestamp").notNull().defaultNow(),
  bytesIn: integer("bytes_in").notNull(),
  bytesOut: integer("bytes_out").notNull(),
  activeConnections: integer("active_connections").notNull(),
});

// === BASE SCHEMAS ===
export const insertNodeSchema = createInsertSchema(nodes).omit({ id: true });
export const insertBlockSchema = createInsertSchema(blocks).omit({ id: true });
export const insertTransferSchema = createInsertSchema(transfers).omit({ id: true });
export const insertMessageSchema = createInsertSchema(messages).omit({ id: true });
export const insertNetworkStatSchema = createInsertSchema(networkStats).omit({ id: true });

// === EXPLICIT API CONTRACT TYPES ===

export type Node = typeof nodes.$inferSelect;
export type InsertNode = z.infer<typeof insertNodeSchema>;
export type UpdateNodeRequest = Partial<InsertNode>;

export type Block = typeof blocks.$inferSelect;
export type InsertBlock = z.infer<typeof insertBlockSchema>;

export type Transfer = typeof transfers.$inferSelect;
export type InsertTransfer = z.infer<typeof insertTransferSchema>;
export type UpdateTransferRequest = Partial<InsertTransfer>;

export type Message = typeof messages.$inferSelect;
export type InsertMessage = z.infer<typeof insertMessageSchema>;

export type NetworkStat = typeof networkStats.$inferSelect;
export type InsertNetworkStat = z.infer<typeof insertNetworkStatSchema>;

// Custom request/response types
export interface DashboardStatsResponse {
  totalNodes: number;
  onlineNodes: number;
  totalTransfers: number;
  totalBlocks: number;
  networkHealth: string; // 'Optimal', 'Degraded', 'Critical'
}
