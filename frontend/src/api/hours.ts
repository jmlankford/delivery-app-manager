import apiClient from "./client";

export async function fetchHours() {
  const res = await apiClient.get("/hours");
  return res.data;
}

export async function setMasterToggle(open: boolean, reason?: string) {
  const res = await apiClient.post("/hours/master-toggle", { open, reason });
  return res.data;
}
