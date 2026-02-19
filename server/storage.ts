import { db } from "./db";
import {
  nodes, blocks, transfers, messages, networkStats,
  type Node, type InsertNode, type UpdateNodeRequest,
  type Block, type InsertBlock,
  type Transfer, type InsertTransfer, type UpdateTransferRequest,
  type Message, type InsertMessage,
  type NetworkStat, type InsertNetworkStat,
  type DashboardStatsResponse
} from "@shared/schema";
import { eq, desc } from "drizzle-orm";

export interface IStorage {
  // Nodes
  getNodes(): Promise<Node[]>;
  getNode(id: number): Promise<Node | undefined>;
  createNode(node: InsertNode): Promise<Node>;
  updateNode(id: number, updates: UpdateNodeRequest): Promise<Node>;
  
  // Blocks
  getBlocks(): Promise<Block[]>;
  createBlock(block: InsertBlock): Promise<Block>;
  
  // Transfers
  getTransfers(): Promise<Transfer[]>;
  createTransfer(transfer: InsertTransfer): Promise<Transfer>;
  updateTransfer(id: number, updates: UpdateTransferRequest): Promise<Transfer>;
  
  // Messages
  getMessages(): Promise<Message[]>;
  createMessage(message: InsertMessage): Promise<Message>;
  
  // Stats
  getDashboardStats(): Promise<DashboardStatsResponse>;
  getNetworkStats(): Promise<NetworkStat[]>;
  createNetworkStat(stat: InsertNetworkStat): Promise<NetworkStat>;
}

export class DatabaseStorage implements IStorage {
  async getNodes(): Promise<Node[]> {
    return await db.select().from(nodes);
  }

  async getNode(id: number): Promise<Node | undefined> {
    const [node] = await db.select().from(nodes).where(eq(nodes.id, id));
    return node;
  }

  async createNode(insertNode: InsertNode): Promise<Node> {
    const [node] = await db.insert(nodes).values(insertNode).returning();
    return node;
  }

  async updateNode(id: number, updates: UpdateNodeRequest): Promise<Node> {
    const [updated] = await db.update(nodes).set(updates).where(eq(nodes.id, id)).returning();
    return updated;
  }

  async getBlocks(): Promise<Block[]> {
    return await db.select().from(blocks).orderBy(desc(blocks.blockIndex));
  }

  async createBlock(block: InsertBlock): Promise<Block> {
    const [newBlock] = await db.insert(blocks).values(block).returning();
    return newBlock;
  }

  async getTransfers(): Promise<Transfer[]> {
    return await db.select().from(transfers).orderBy(desc(transfers.startedAt));
  }

  async createTransfer(transfer: InsertTransfer): Promise<Transfer> {
    const [newTransfer] = await db.insert(transfers).values(transfer).returning();
    return newTransfer;
  }

  async updateTransfer(id: number, updates: UpdateTransferRequest): Promise<Transfer> {
    const [updated] = await db.update(transfers).set(updates).where(eq(transfers.id, id)).returning();
    return updated;
  }

  async getMessages(): Promise<Message[]> {
    return await db.select().from(messages).orderBy(desc(messages.timestamp));
  }

  async createMessage(message: InsertMessage): Promise<Message> {
    const [newMessage] = await db.insert(messages).values(message).returning();
    return newMessage;
  }

  async getDashboardStats(): Promise<DashboardStatsResponse> {
    const allNodes = await this.getNodes();
    const allTransfers = await this.getTransfers();
    const allBlocks = await this.getBlocks();
    
    return {
      totalNodes: allNodes.length,
      onlineNodes: allNodes.filter(n => n.status === 'online').length,
      totalTransfers: allTransfers.length,
      totalBlocks: allBlocks.length,
      networkHealth: 'Optimal'
    };
  }

  async getNetworkStats(): Promise<NetworkStat[]> {
    return await db.select().from(networkStats).orderBy(desc(networkStats.timestamp)).limit(50);
  }
  
  async createNetworkStat(stat: InsertNetworkStat): Promise<NetworkStat> {
    const [newStat] = await db.insert(networkStats).values(stat).returning();
    return newStat;
  }
}

export const storage = new DatabaseStorage();
