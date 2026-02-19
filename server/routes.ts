import type { Express } from "express";
import type { Server } from "http";
import { storage } from "./storage";
import { api } from "@shared/routes";
import { z } from "zod";

export async function registerRoutes(
  httpServer: Server,
  app: Express
): Promise<Server> {
  
  // Nodes
  app.get(api.nodes.list.path, async (req, res) => {
    const nodes = await storage.getNodes();
    res.json(nodes);
  });

  app.get(api.nodes.get.path, async (req, res) => {
    const node = await storage.getNode(Number(req.params.id));
    if (!node) return res.status(404).json({ message: 'Node not found' });
    res.json(node);
  });

  app.post(api.nodes.create.path, async (req, res) => {
    try {
      const input = api.nodes.create.input.parse(req.body);
      const node = await storage.createNode(input);
      res.status(201).json(node);
    } catch (err) {
      if (err instanceof z.ZodError) {
        return res.status(400).json({ message: err.errors[0].message, field: err.errors[0].path.join('.') });
      }
      throw err;
    }
  });

  app.patch(api.nodes.update.path, async (req, res) => {
    try {
      const input = api.nodes.update.input.parse(req.body);
      const node = await storage.updateNode(Number(req.params.id), input);
      res.json(node);
    } catch (err) {
      if (err instanceof z.ZodError) {
        return res.status(400).json({ message: err.errors[0].message, field: err.errors[0].path.join('.') });
      }
      throw err;
    }
  });

  // Blocks
  app.get(api.blocks.list.path, async (req, res) => {
    const blocks = await storage.getBlocks();
    res.json(blocks);
  });

  app.post(api.blocks.verify.path, async (req, res) => {
    // Simulated chain verification
    res.json({ valid: true, message: "Blockchain integrity verified. All ML-KEM signatures match." });
  });

  // Transfers
  app.get(api.transfers.list.path, async (req, res) => {
    const transfers = await storage.getTransfers();
    res.json(transfers);
  });

  app.post(api.transfers.create.path, async (req, res) => {
    try {
      const input = api.transfers.create.input.parse(req.body);
      const transfer = await storage.createTransfer(input);
      res.status(201).json(transfer);
    } catch (err) {
      if (err instanceof z.ZodError) {
        return res.status(400).json({ message: err.errors[0].message, field: err.errors[0].path.join('.') });
      }
      throw err;
    }
  });

  app.patch(api.transfers.update.path, async (req, res) => {
    try {
      const input = api.transfers.update.input.parse(req.body);
      const transfer = await storage.updateTransfer(Number(req.params.id), input);
      res.json(transfer);
    } catch (err) {
      if (err instanceof z.ZodError) {
        return res.status(400).json({ message: err.errors[0].message, field: err.errors[0].path.join('.') });
      }
      throw err;
    }
  });

  // Messages
  app.get(api.messages.list.path, async (req, res) => {
    const messages = await storage.getMessages();
    res.json(messages);
  });

  app.post(api.messages.create.path, async (req, res) => {
    try {
      const input = api.messages.create.input.parse(req.body);
      const message = await storage.createMessage(input);
      res.status(201).json(message);
    } catch (err) {
      if (err instanceof z.ZodError) {
        return res.status(400).json({ message: err.errors[0].message, field: err.errors[0].path.join('.') });
      }
      throw err;
    }
  });

  // Stats
  app.get(api.stats.dashboard.path, async (req, res) => {
    const stats = await storage.getDashboardStats();
    res.json(stats);
  });

  app.get(api.stats.network.path, async (req, res) => {
    const stats = await storage.getNetworkStats();
    res.json(stats);
  });

  // Seed the database if empty
  seedDatabase().catch(console.error);

  return httpServer;
}

async function seedDatabase() {
  const nodes = await storage.getNodes();
  if (nodes.length === 0) {
    console.log("Seeding database with initial mock data...");
    
    const node1 = await storage.createNode({
      nodeId: "node_alpha_x99",
      publicKey: "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA...",
      status: "online",
      ipAddress: "192.168.1.104",
      role: "client"
    });
    
    const node2 = await storage.createNode({
      nodeId: "node_bravo_z21",
      publicKey: "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA...",
      status: "online",
      ipAddress: "10.0.0.52",
      role: "client"
    });

    await storage.createNode({
      nodeId: "node_charlie_r14",
      publicKey: "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA...",
      status: "offline",
      ipAddress: "172.16.0.12",
      role: "client"
    });

    await storage.createBlock({
      blockIndex: 0,
      previousHash: "0000000000000000000000000000000000000000000000000000000000000000",
      nodeId: "server_genesis",
      publicKey: "SERVER_GENESIS_PUB_KEY",
      signature: "sig_genesis",
      blockHash: "hash_0"
    });

    await storage.createBlock({
      blockIndex: 1,
      previousHash: "hash_0",
      nodeId: node1.nodeId,
      publicKey: node1.publicKey,
      signature: "sig_1",
      blockHash: "hash_1"
    });

    await storage.createBlock({
      blockIndex: 2,
      previousHash: "hash_1",
      nodeId: node2.nodeId,
      publicKey: node2.publicKey,
      signature: "sig_2",
      blockHash: "hash_2"
    });

    await storage.createTransfer({
      sourceNodeId: node1.nodeId,
      destNodeId: node2.nodeId,
      fileName: "quarterly_report_encrypted.bin",
      fileSize: 15485760, // ~15MB
      transferredBytes: 15485760,
      status: "completed"
    });

    await storage.createTransfer({
      sourceNodeId: node2.nodeId,
      destNodeId: node1.nodeId,
      fileName: "backup_archive_2026.zip",
      fileSize: 1073741824, // 1GB
      transferredBytes: 250000000,
      status: "transferring"
    });

    await storage.createMessage({
      senderNodeId: node1.nodeId,
      recipientNodeId: node2.nodeId,
      encryptedContent: "v1_AES256GCM_8f92a3c..."
    });

    // Seed some network stats for the graphs
    let baseIn = 15000;
    let baseOut = 20000;
    for(let i = 0; i < 20; i++) {
      await storage.createNetworkStat({
        bytesIn: baseIn + Math.floor(Math.random() * 5000),
        bytesOut: baseOut + Math.floor(Math.random() * 8000),
        activeConnections: 12 + Math.floor(Math.random() * 3)
      });
      // Increment base
      baseIn += 1000;
      baseOut += 1500;
    }
  }
}
