import { createStore } from "zustand/vanilla";

export type User = {
  id: string;
  name: string;
  userName: string;
  bio: string | null;
  location: string | null;
  githubUrl: string | null;
  profileImageUrl: string | null;
};

export type UserStore = {
  user: User | null;
  setUser: (user: User) => void;
  clearUser: () => void;
};

export const createUserStore = () =>
  createStore<UserStore>()((set) => ({
    user: null,
    setUser: (user) => set({ user }),
    clearUser: () => set({ user: null }),
  }));
