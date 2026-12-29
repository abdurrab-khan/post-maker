import type { Metadata } from "next";
import Image from "next/image";
import { Card } from "@/components/ui/card";
import GithubLoginButton from "./_components/GithubLoginButton";
import LoginBackdrop from "./_components/LoginBackdrop";
import LoginHeader from "./_components/LoginHeader";

export const metadata: Metadata = {
  title: "Sign in · Post Maker",
  description: "Sign in to Post Maker with GitHub.",
};

function Login() {
  return (
    <div className="relative isolate flex min-h-svh flex-1 flex-col overflow-hidden bg-background text-foreground">
      <LoginBackdrop />
      <LoginHeader />

      <main className="relative z-10 flex flex-1 items-center justify-center p-4 sm:p-6">
        <Card className="w-full max-w-md gap-4 rounded-xl border border-border bg-surface px-6 py-6 ring-0">
          <div className="flex items-start gap-3">
            <Image
              src="/logo-mark.svg"
              alt=""
              width={40}
              height={40}
              preload
              unoptimized
              className="size-10 shrink-0 rounded-md border border-border bg-surface-elevated p-2"
            />
            <div className="flex min-w-0 flex-col gap-1">
              <h1 className="font-heading text-headline-md text-balance text-foreground">
                Sign in to Post Maker
              </h1>
              <p className="text-body-md text-pretty text-muted-foreground">
                Turn GitHub commits and pull requests into technical Learn in
                Public posts.
              </p>
            </div>
          </div>

          <hr className="h-px w-full border-0 bg-border" />

          <GithubLoginButton />
        </Card>
      </main>

      <footer
        aria-hidden="true"
        className="relative z-10 h-9 shrink-0 border-t border-border/70"
      />
    </div>
  );
}

export default Login;
