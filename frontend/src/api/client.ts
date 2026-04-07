import axios from "axios";

const apiClient = axios.create({
  baseURL: "/api/v1",
  headers: { "Content-Type": "application/json" },
  timeout: 15_000,
});

apiClient.interceptors.response.use(
  (res) => res,
  (err) => {
    console.error("API error:", err.response?.data ?? err.message);
    return Promise.reject(err);
  }
);

export default apiClient;
