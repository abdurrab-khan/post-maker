import { createStore } from "zustand/vanilla";

export type User = {
  id: string;
  location: string | null;
  githubUrl: string;
  profileImageUrl: string;
  createdAt: string;
  userName: string;
  name: string;
  bio: string | null;
  scope: string;
  updatedAt: string;
};

export type UserStore = {
  user: User | null;
  setUser: (user: User) => void;
  clearUser: () => void;
};

export const createUserStore = () =>
  createStore<UserStore>()((set) => ({
    user: null,
    clearUser: () => set({ user: null }),
    setUser: async (user: User) => set({ user: user }),
  }));
