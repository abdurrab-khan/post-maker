"use client";
import api from "@/api/axios";
import { useQuery } from "@tanstack/react-query";

function User() {
  const user = useQuery({
    queryKey: ["user"],
    queryFn: () => api.get("auth/me").then((res) => res.data),
    retry: 3,
  });

  if (user.isPending) {
    return "Loading...";
  }

  return (
    <div>
      <h2 className="text-2xl font-bold mb-2">User Info</h2>
    </div>
  );
}

export default User;
