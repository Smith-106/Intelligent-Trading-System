/**
 * Session-scoped Bearer token store for QuantFlow Station (W3-PR4).
 *
 * Keeps the operator's QUANTFLOW_STATION_TOKEN in `sessionStorage` (cleared
 * when the browser tab closes; never persisted in localStorage) and triggers
 * `AuthTokenDialog` automatically whenever any `/api/*` endpoint returns 401.
 */

import { create } from "zustand";

const STORAGE_KEY = "quantflow.station.bearer_token";

function readStoredToken(): string {
  try {
    return window.sessionStorage.getItem(STORAGE_KEY) ?? "";
  } catch {
    return "";
  }
}

function writeStoredToken(token: string): void {
  try {
    if (token) {
      window.sessionStorage.setItem(STORAGE_KEY, token);
    } else {
      window.sessionStorage.removeItem(STORAGE_KEY);
    }
  } catch {
    // Ignore storage errors in restricted contexts.
  }
}

interface AuthStoreState {
  token: string;
  authRequired: boolean;
  lastError: string | null;
  promptForAuth: (errorMessage?: string) => void;
  submitToken: (token: string) => void;
  clearToken: () => void;
  dismissPrompt: () => void;
}

export const useAuthStore = create<AuthStoreState>((set) => ({
  token: readStoredToken(),
  authRequired: false,
  lastError: null,
  promptForAuth: (errorMessage) =>
    set({
      authRequired: true,
      lastError: errorMessage ?? "后端已启用 QUANTFLOW_STATION_TOKEN 鉴权，请输入有效的 Bearer Token。",
    }),
  submitToken: (rawToken) => {
    const trimmed = rawToken.trim();
    writeStoredToken(trimmed);
    set({
      token: trimmed,
      authRequired: false,
      lastError: null,
    });
  },
  clearToken: () => {
    writeStoredToken("");
    set({ token: "", lastError: null });
  },
  dismissPrompt: () => set({ authRequired: false }),
}));

export function getStationToken(): string {
  return useAuthStore.getState().token || readStoredToken();
}
