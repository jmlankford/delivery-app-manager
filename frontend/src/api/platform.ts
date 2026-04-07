import apiClient from "./client";
import type { AllPlatformStatus } from "@/types/platform";

export async function fetchPlatformStatus() {
  const res = await apiClient.get<AllPlatformStatus>("/platform-status");
  return res.data;
}
