/**
 * Playwright Agent Coordination System - Types
 *
 * Enables multiple Claude agents to share browser resources
 * without conflicts or race conditions.
 */

export type ContextStatus = 'available' | 'reserved' | 'shared';

export interface BrowserContext {
  id: string;
  status: ContextStatus;
  agentId: string | null;
  reservedAt: string | null;
  purpose: string | null;
  lastActivity: string | null;
}

export interface SharedSession {
  sessionId: string;
  contextId: string;
  ownerAgentId: string;
  allowedAgentIds: string[];
  createdAt: string;
  expiresAt: string | null;
}

export interface CoordinatorConfig {
  maxContexts: number;
  reservationTimeoutMs: number;
  cleanupIntervalMs: number;
  lockTimeoutMs: number;
  lockRetryDelayMs: number;
  maxLockRetries: number;
}

export interface CoordinatorState {
  version: number;
  updatedAt: string;
  config: CoordinatorConfig;
  contexts: Record<string, BrowserContext>;
  sharedSessions: Record<string, SharedSession>;
  waitingAgents: WaitingAgent[];
}

export interface WaitingAgent {
  agentId: string;
  requestedAt: string;
  purpose: string;
  priority: 'normal' | 'high';
}

export interface ReservationResult {
  success: boolean;
  contextId?: string;
  error?: string;
  waitPosition?: number;
  estimatedWaitMs?: number;
}

export interface ReleaseResult {
  success: boolean;
  contextId?: string;
  error?: string;
}

export interface ShareResult {
  success: boolean;
  sessionId?: string;
  error?: string;
}

// Events for coordination logging
export type CoordinatorEvent =
  | { type: 'reserved'; agentId: string; contextId: string; purpose: string }
  | { type: 'released'; agentId: string; contextId: string }
  | { type: 'shared'; ownerAgentId: string; targetAgentId: string; sessionId: string }
  | { type: 'timeout'; agentId: string; contextId: string }
  | { type: 'cleanup'; staleContexts: string[] }
  | { type: 'error'; agentId: string; message: string };

export interface EventLog {
  timestamp: string;
  event: CoordinatorEvent;
}
