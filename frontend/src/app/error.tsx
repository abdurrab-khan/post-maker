"use client";

function Error({ error, retry }: { error: unknown; retry: () => void }) {
  return (
    <div className="flex flex-col items-center justify-center h-screen">
      <h1 className="text-4xl font-bold mb-4">An error occurred</h1>
    </div>
  );
}

export default Error;
