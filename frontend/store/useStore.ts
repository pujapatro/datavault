import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { User } from "@/types";

interface Toast {
  id: number;
  message: string;
  kind: "success" | "error" | "info";
}

interface AppState {
  accessToken: string | null;
  refreshToken: string | null;
  user: User | null;
  toasts: Toast[];
  setAuth: (access: string, refresh: string, user: User) => void;
  setAccessToken: (access: string) => void;
  logout: () => void;
  pushToast: (message: string, kind?: Toast["kind"]) => void;
  dismissToast: (id: number) => void;
}

export const useStore = create<AppState>()(
  persist(
    (set) => ({
      accessToken: null,
      refreshToken: null,
      user: null,
      toasts: [],
      setAuth: (access, refresh, user) =>
        set({ accessToken: access, refreshToken: refresh, user }),
      setAccessToken: (access) => set({ accessToken: access }),
      logout: () => set({ accessToken: null, refreshToken: null, user: null }),
      pushToast: (message, kind = "info") =>
        set((s) => ({
          toasts: [...s.toasts, { id: Date.now() + Math.random(), message, kind }],
        })),
      dismissToast: (id) =>
        set((s) => ({ toasts: s.toasts.filter((t) => t.id !== id) })),
    }),
    {
      name: "datavault-auth",
      partialize: (s) => ({
        accessToken: s.accessToken,
        refreshToken: s.refreshToken,
        user: s.user,
      }),
    }
  )
);
