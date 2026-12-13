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
        <div>
          <p className="p-3 text-sm text-blue-400/60">
            This is a simple post maker app built with Next.js 13, Tailwind CSS,
            and Axios. It allows users to create and manage posts easily. The
            app fetches data from an API endpoint and displays it on the
            homepage.
          </p>
        </div>
      </Suspense>
    </main>
  );
}
