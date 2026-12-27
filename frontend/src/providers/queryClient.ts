import { QueryClient } from "@tanstack/react-query";
import axios from "axios";

/**
 * Creates a new QueryClient instance with default options.
 */
function makeQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        refetchOnWindowFocus: false, // Don't refetch on window focus
        staleTime: 60 * 1000, // 1 minute, mean data is considered fresh for 1 minute
        gcTime: 5 * 60 * 1000, // 5 minutes, mean data is garbage collected after 5 minutes
        retry: (failureCount, error) =>
          !(axios.isAxiosError(error) && error.response?.status === 401) &&
          failureCount < 3,
      },
    },
  });
}

// Shared browser-side QueryClient instance
let browserQueryClient: QueryClient | undefined = undefined;

/**
 * Returns a QueryClient instance.
 * - Server: always creates a new client.
 * - Browser: reuses an existing client if available.
 */
function getQueryClient() {
  // Server: always make a new query client
  if (typeof window === "undefined") {
    return makeQueryClient();
  }

  // Browser: make a new query client if we don't already have one
  if (!browserQueryClient) {
    browserQueryClient = makeQueryClient();
  }

  return browserQueryClient;
}

export default getQueryClient;
