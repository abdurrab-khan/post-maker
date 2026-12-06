import axios from "@/api/axios";
import { Suspense } from "react";

const Component = async () => {
  const res = await axios.get("/");
  const message = JSON.parse(res.data).message || "No Message";
  return <span className="text-sm px-3 text-blue-400/60">{message}</span>;
};

export default async function Home() {
  return (
    <main className="flex-1 size-full bg-black text-white">
      <Suspense fallback="Loading....">
        <h1 className="p-3 text-4xl">Hello world</h1>
        <Component />
      </Suspense>
    </main>
  );
}
