import type { Platform } from "./order";

export interface PlatformStatus {
  platform: Platform;
  is_online: boolean | null;
  accepting_orders: boolean | null;
  last_checked_at: string | null;
  last_error: string | null;
}

export type AllPlatformStatus = Record<Platform, PlatformStatus>;
