import { createStore } from "zustand/vanilla";

export type CounterStore = {
  count: number;
  increase: () => void;
  decrease: () => void;
};

export const createCounterStore = () =>
  createStore<CounterStore>()((set) => ({
    count: 0,
    increase: () => set((state) => ({ count: state.count + 1 })),
    decrease: () => set((state) => ({ count: state.count - 1 })),
  }));
