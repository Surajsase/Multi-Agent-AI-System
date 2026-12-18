import { useAuthStore } from "./store/auth";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface CacheEntry {
  data: any;
  timestamp: number;
}

const apiCache = new Map<string, CacheEntry>();
const CACHE_TTL_MS = 15000; // 15 seconds

interface RequestOptions extends RequestInit {
  bypassCache?: boolean;
}

function getAuthToken(): string | null {
  // Try state store
  const stateToken = useAuthStore.getState().token;
  if (stateToken) return stateToken;

  // Fallback to localStorage directly
  try {
    const stored = localStorage.getItem("nexus-auth-storage");
    if (stored) {
      const parsed = JSON.parse(stored);
      return parsed?.state?.token || null;
    }
  } catch (e) {}
  return null;
}

export async function apiFetch<T>(endpoint: string, options: RequestOptions = {}): Promise<T> {
  const { bypassCache = false, headers: customHeaders, ...fetchOptions } = options;
  const isGet = !fetchOptions.method || fetchOptions.method.toUpperCase() === "GET";
  
  // Format endpoint URL
  const cleanEndpoint = endpoint.startsWith("/") ? endpoint : `/${endpoint}`;
  const url = cleanEndpoint.startsWith("http") ? cleanEndpoint : `${BASE_URL}${cleanEndpoint}`;

  // Cache resolution
  const cacheKey = `${url}:${getAuthToken() || ""}`;
  if (isGet && !bypassCache) {
    const cached = apiCache.get(cacheKey);
    if (cached && Date.now() - cached.timestamp < CACHE_TTL_MS) {
      return cached.data as T;
    }
  }

  // Setup headers
  const headers = new Headers(customHeaders);
  if (!headers.has("Content-Type") && !(fetchOptions.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const token = getAuthToken();
  if (token && !headers.has("Authorization")) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(url, {
    ...fetchOptions,
    headers,
  });

  if (!response.ok) {
    let errorMsg = `API Error: ${response.statusText}`;
    try {
      const errJson = await response.json();
      errorMsg = errJson.detail || errJson.message || errorMsg;
    } catch (e) {}
    throw new Error(errorMsg);
  }

  const data = await response.json();

  // Cache store
  if (isGet) {
    apiCache.set(cacheKey, {
      data,
      timestamp: Date.now(),
    });
  } else {
    // Clear cache on write operations to prevent stale reads
    apiCache.clear();
  }

  return data as T;
}
