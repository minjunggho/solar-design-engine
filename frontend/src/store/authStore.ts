import { create } from "zustand";
import type { User } from "@/types";
import { clearToken, setToken } from "@/lib/api";

interface AuthStore {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  login: (token: string, user: User) => void;
  logout: () => void;
  setUser: (user: User) => void;
}

export const useAuthStore = create<AuthStore>((set) => ({
  user: null,
  token: null,
  isAuthenticated: false,
  login: (token, user) => {
    setToken(token);
    set({ token, user, isAuthenticated: true });
  },
  logout: () => {
    clearToken();
    set({ token: null, user: null, isAuthenticated: false });
  },
  setUser: (user) => set({ user, isAuthenticated: true }),
}));
