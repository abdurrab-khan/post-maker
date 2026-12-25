"use client";

import { useStore } from "zustand";
import { createContext, useContext, useState, type ReactNode } from "react";
import { createCounterStore, type CounterStore } from "@/store/counter";
import { createUserStore, type UserStore } from "@/store/user";

type CounterStoreApi = ReturnType<typeof createCounterStore>;
type UserStoreApi = ReturnType<typeof createUserStore>;

type StoreContextValue = {
  counter: CounterStoreApi;
  user: UserStoreApi;
};

const StoreContext = createContext<StoreContextValue | null>(null);

export function StoreProvider({ children }: { children: ReactNode }) {
  const [stores] = useState<StoreContextValue>(() => ({
    counter: createCounterStore(),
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

export function useCounterStore<T>(selector: (store: CounterStore) => T): T {
  const stores = useStores();
  return useStore(stores.counter, selector);
}

export function useUserStore<T>(selector: (store: UserStore) => T): T {
  const stores = useStores();
  return useStore(stores.user, selector);
}
