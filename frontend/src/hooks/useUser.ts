"use client";

import { useEffect } from "react";
import { useQuery } from "@tanstack/react-query";

import api from "@/api/axios";
import { useUserStore } from "@/providers";
import type { User } from "@/store/user";

export function useUser() {
  const setUser = useUserStore((state) => state.setUser);

  const query = useQuery<User>({
    queryKey: ["user"],
    queryFn: () => api.get<User>("/auth/me").then((response) => response.data),
  });

  useEffect(() => {
    if (query.data) {
      void setUser(query.data);
    }
  }, [query.data, setUser]);

  return query;
}
