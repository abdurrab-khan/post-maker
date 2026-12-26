"use client";

import { useCallback, useEffect, useState } from "react";
import { LoaderCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "cn";

function getGithubLoginUrl() {
  const apiUrl = process.env.NEXT_PUBLIC_API_URL;

  if (!apiUrl) {
    return null;
  }

  return `${apiUrl.replace(/\/+$/, "")}/auth/github/login`;
}

function GithubMark({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 16 16"
      fill="currentColor"
      aria-hidden="true"
      className={className}
    >
      <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.012 8.012 0 0 0 16 8c0-4.42-3.58-8-8-8Z" />
    </svg>
  );
}

function GithubLoginButton() {
  const [error, setError] = useState("");
  const [isRedirecting, setIsRedirecting] = useState(false);

  const startGithubLogin = useCallback(() => {
    if (isRedirecting) return;

    const loginUrl = getGithubLoginUrl();
    if (!loginUrl) {
      setError(
        "GitHub login is not configured. Please check the environment variables and try again.",
      );
      return;
    }

    setError("");
    setIsRedirecting(true);
    window.location.assign(loginUrl);
  }, [isRedirecting]);

  useEffect(() => {
    function handleKeyDown(event: KeyboardEvent) {
      if (event.repeat) return;
      if (!(event.metaKey || event.ctrlKey) || event.key !== "Enter") return;
      event.preventDefault();
      startGithubLogin();
    }
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [startGithubLogin]);

  return (
    <div className="flex w-full flex-col items-center">
      <Button
        type="button"
        size="lg"
        onClick={startGithubLogin}
        disabled={isRedirecting}
        aria-busy={isRedirecting}
        aria-keyshortcuts="Control+Enter Meta+Enter"
        className="h-10 w-full gap-2 rounded-lg bg-primary-solid px-4 font-mono text-[13px] font-medium text-on-primary-solid shadow-[0_1px_0_0_rgba(255,255,255,0.08)_inset,0_4px_12px_-8px_rgba(37,99,235,0.35)] hover:bg-primary hover:shadow-[0_1px_0_0_rgba(255,255,255,0.1)_inset,0_6px_16px_-8px_rgba(59,130,246,0.4)] focus-visible:border-primary focus-visible:ring-primary/30 active:translate-y-px disabled:opacity-70 disabled:shadow-none"
      >
        {isRedirecting ? (
          <LoaderCircle aria-hidden="true" className="animate-spin" />
        ) : (
          <GithubMark className="size-4" />
        )}
        {isRedirecting ? "Connecting to GitHub..." : "Continue with GitHub"}
      </Button>

      <p
        role="status"
        aria-live="polite"
        className={cn(
          "mt-3 min-h-6 text-center font-mono text-[11px] leading-4 wrap-break-word text-pretty text-muted-foreground",
          error && "text-destructive",
        )}
      >
        {error
          ? error
          : isRedirecting
            ? "Redirecting to github.com/login/oauth/authorize..."
            : "Press Control+Enter or Command+Enter to sign in."}
      </p>
    </div>
  );
}

export default GithubLoginButton;
