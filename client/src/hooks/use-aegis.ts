import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, buildUrl } from "@shared/routes";
import { 
  InsertNode, 
  InsertTransfer, 
  InsertMessage,
  Node,
  Block,
  Transfer,
  Message,
  NetworkStat,
  DashboardStatsResponse
} from "@shared/schema";

// === NODES ===

export function useNodes() {
  return useQuery({
    queryKey: [api.nodes.list.path],
    queryFn: async () => {
      const res = await fetch(api.nodes.list.path, { credentials: "include" });
      if (!res.ok) throw new Error("Failed to fetch nodes");
      return api.nodes.list.responses[200].parse(await res.json());
    },
  });
}

export function useNode(id: number) {
  return useQuery({
    queryKey: [api.nodes.get.path, id],
    queryFn: async () => {
      const url = buildUrl(api.nodes.get.path, { id });
      const res = await fetch(url, { credentials: "include" });
      if (res.status === 404) return null;
      if (!res.ok) throw new Error("Failed to fetch node");
      return api.nodes.get.responses[200].parse(await res.json());
    },
    enabled: !!id,
  });
}

export function useCreateNode() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (data: InsertNode) => {
      const res = await fetch(api.nodes.create.path, {
        method: api.nodes.create.method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
        credentials: "include",
      });
      if (!res.ok) throw new Error("Failed to create node");
      return api.nodes.create.responses[201].parse(await res.json());
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [api.nodes.list.path] }),
  });
}

// === BLOCKS ===

export function useBlocks() {
  return useQuery({
    queryKey: [api.blocks.list.path],
    queryFn: async () => {
      const res = await fetch(api.blocks.list.path, { credentials: "include" });
      if (!res.ok) throw new Error("Failed to fetch blocks");
      return api.blocks.list.responses[200].parse(await res.json());
    },
    refetchInterval: 5000, // Real-time feel
  });
}

export function useVerifyBlockChain() {
  return useMutation({
    mutationFn: async () => {
      const res = await fetch(api.blocks.verify.path, { 
        method: api.blocks.verify.method,
        credentials: "include" 
      });
      if (!res.ok) throw new Error("Failed to verify chain");
      return api.blocks.verify.responses[200].parse(await res.json());
    },
  });
}

// === TRANSFERS ===

export function useTransfers() {
  return useQuery({
    queryKey: [api.transfers.list.path],
    queryFn: async () => {
      const res = await fetch(api.transfers.list.path, { credentials: "include" });
      if (!res.ok) throw new Error("Failed to fetch transfers");
      return api.transfers.list.responses[200].parse(await res.json());
    },
    refetchInterval: 3000,
  });
}

export function useCreateTransfer() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (data: InsertTransfer) => {
      const res = await fetch(api.transfers.create.path, {
        method: api.transfers.create.method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
        credentials: "include",
      });
      if (!res.ok) throw new Error("Failed to create transfer");
      return api.transfers.create.responses[201].parse(await res.json());
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [api.transfers.list.path] }),
  });
}

// === MESSAGES ===

export function useMessages() {
  return useQuery({
    queryKey: [api.messages.list.path],
    queryFn: async () => {
      const res = await fetch(api.messages.list.path, { credentials: "include" });
      if (!res.ok) throw new Error("Failed to fetch messages");
      return api.messages.list.responses[200].parse(await res.json());
    },
    refetchInterval: 2000,
  });
}

export function useCreateMessage() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (data: InsertMessage) => {
      const res = await fetch(api.messages.create.path, {
        method: api.messages.create.method,
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
        credentials: "include",
      });
      if (!res.ok) throw new Error("Failed to send message");
      return api.messages.create.responses[201].parse(await res.json());
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [api.messages.list.path] }),
  });
}

// === STATS ===

export function useDashboardStats() {
  return useQuery({
    queryKey: [api.stats.dashboard.path],
    queryFn: async () => {
      const res = await fetch(api.stats.dashboard.path, { credentials: "include" });
      if (!res.ok) throw new Error("Failed to fetch dashboard stats");
      return api.stats.dashboard.responses[200].parse(await res.json());
    },
    refetchInterval: 5000,
  });
}

export function useNetworkStats() {
  return useQuery({
    queryKey: [api.stats.network.path],
    queryFn: async () => {
      const res = await fetch(api.stats.network.path, { credentials: "include" });
      if (!res.ok) throw new Error("Failed to fetch network stats");
      return api.stats.network.responses[200].parse(await res.json());
    },
    refetchInterval: 5000,
  });
}
