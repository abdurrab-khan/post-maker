"use client";

import { useStore } from "zustand";
import { createUserStore, type UserStore } from "@/store/user";
import { createContext, useContext, useState, type ReactNode } from "react";

type UserStoreApi = ReturnType<typeof createUserStore>;

type StoreContextValue = {
  user: UserStoreApi;
};

const StoreContext = createContext<StoreContextValue | null>(null);

export function StoreProvider({ children }: { children: ReactNode }) {
  const [stores] = useState<StoreContextValue>(() => ({
    user: createUserStore(),
  }));

  return (
    <StoreContext.Provider value={stores}>{children}</StoreContext.Provider>
  );
}

function useStores() {
  const stores = useContext(StoreContext);
  if (!stores) {
    throw new Error("Store hooks must be used inside StoreProvider");
  }
  return stores;
}

export function useUserStore<T>(selector: (store: UserStore) => T): T {
  const stores = useStores();
  return useStore(stores.user, selector);
}
