import { z } from 'zod';
import { insertNodeSchema, insertBlockSchema, insertTransferSchema, insertMessageSchema } from './schema';

export const errorSchemas = {
  validation: z.object({
    message: z.string(),
    field: z.string().optional(),
  }),
  notFound: z.object({
    message: z.string(),
  }),
  internal: z.object({
    message: z.string(),
  }),
};

export const api = {
  nodes: {
    list: {
      method: 'GET' as const,
      path: '/api/nodes' as const,
      responses: {
        200: z.array(z.custom<import('./schema').Node>()),
      },
    },
    get: {
      method: 'GET' as const,
      path: '/api/nodes/:id' as const,
      responses: {
        200: z.custom<import('./schema').Node>(),
        404: errorSchemas.notFound,
      },
    },
    create: {
      method: 'POST' as const,
      path: '/api/nodes' as const,
      input: insertNodeSchema,
      responses: {
        201: z.custom<import('./schema').Node>(),
        400: errorSchemas.validation,
      },
    },
    update: {
      method: 'PATCH' as const,
      path: '/api/nodes/:id' as const,
      input: insertNodeSchema.partial(),
      responses: {
        200: z.custom<import('./schema').Node>(),
        404: errorSchemas.notFound,
      },
    },
  },
  blocks: {
    list: {
      method: 'GET' as const,
      path: '/api/blocks' as const,
      responses: {
        200: z.array(z.custom<import('./schema').Block>()),
      },
    },
    verify: {
      method: 'POST' as const,
      path: '/api/blocks/verify' as const,
      responses: {
        200: z.object({ valid: z.boolean(), message: z.string() }),
      },
    }
  },
  transfers: {
    list: {
      method: 'GET' as const,
      path: '/api/transfers' as const,
      responses: {
        200: z.array(z.custom<import('./schema').Transfer>()),
      },
    },
    create: {
      method: 'POST' as const,
      path: '/api/transfers' as const,
      input: insertTransferSchema,
      responses: {
        201: z.custom<import('./schema').Transfer>(),
        400: errorSchemas.validation,
      },
    },
    update: {
      method: 'PATCH' as const,
      path: '/api/transfers/:id' as const,
      input: insertTransferSchema.partial(),
      responses: {
        200: z.custom<import('./schema').Transfer>(),
        404: errorSchemas.notFound,
      }
    }
  },
  messages: {
    list: {
      method: 'GET' as const,
      path: '/api/messages' as const,
      responses: {
        200: z.array(z.custom<import('./schema').Message>()),
      },
    },
    create: {
      method: 'POST' as const,
      path: '/api/messages' as const,
      input: insertMessageSchema,
      responses: {
        201: z.custom<import('./schema').Message>(),
        400: errorSchemas.validation,
      },
    }
  },
  stats: {
    dashboard: {
      method: 'GET' as const,
      path: '/api/stats/dashboard' as const,
      responses: {
        200: z.custom<import('./schema').DashboardStatsResponse>(),
      }
    },
    network: {
      method: 'GET' as const,
      path: '/api/stats/network' as const,
      responses: {
        200: z.array(z.custom<import('./schema').NetworkStat>()),
      }
    }
  }
};

export function buildUrl(path: string, params?: Record<string, string | number>): string {
  let url = path;
  if (params) {
    Object.entries(params).forEach(([key, value]) => {
      if (url.includes(`:${key}`)) {
        url = url.replace(`:${key}`, String(value));
      }
    });
  }
  return url;
}
