import type { Metadata } from "next";
import Image from "next/image";
import { Card, CardContent } from "@/components/ui/card";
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

      <main className="relative z-10 flex flex-1 items-center justify-center px-4 py-10">
        <Card className="w-full max-w-115 gap-0 rounded-2xl bg-surface/95 py-0 ring-1 ring-border shadow-[0_1px_0_0_rgba(255,255,255,0.04)_inset,0_24px_64px_-24px_rgba(0,0,0,0.9)] backdrop-blur-sm">
          <CardContent className="flex flex-col px-6 pt-6 pb-1 text-left sm:px-7 sm:pt-7">
            <div className="flex items-start gap-4">
              <div className="flex size-11 shrink-0 items-center justify-center rounded-xl border border-border bg-surface-elevated shadow-[inset_0_1px_0_0_rgba(255,255,255,0.04)]">
                <Image
                  src="/logo-mark.svg"
                  alt=""
                  width={22}
                  height={22}
                  preload
                  unoptimized
                  className="size-5.5"
                />
              </div>
              <div className="min-w-0">
                <h1 className="font-heading text-headline-lg text-foreground">
                  Sign in to Post Maker
                </h1>
                <p className="mt-1.5 text-body-md text-pretty text-muted-foreground">
                  Turn GitHub commits and pull requests into technical Learn in
                  Public posts.
                </p>
              </div>
            </div>

            <hr className="my-5 h-px w-full border-0 bg-border" />

            <GithubLoginButton />
          </CardContent>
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
