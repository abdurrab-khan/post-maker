import Image from "next/image";
import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import { Badge } from "@/components/ui/badge";

const RESOURCE_LINKS = [
  {
    label: "Docs",
    href: "https://github.com/abdurrab-khan/post-maker#readme",
  },
  {
    label: "Changelog",
    href: "https://github.com/abdurrab-khan/post-maker/releases",
  },
] as const;

function LoginHeader() {
  const appVersion = process.env.NEXT_PUBLIC_APP_VERSION?.replace(/^v/i, "");

  return (
    <header className="relative z-10 flex h-14 shrink-0 items-center justify-between gap-3 border-b border-border/70 px-4 sm:px-6">
      <Link
        href="/"
        className="flex min-w-0 items-center gap-2.5 rounded-md outline-none focus-visible:ring-2 focus-visible:ring-ring/50"
      >
        <Image
          src="/logo-mark.svg"
          alt=""
          width={20}
          height={20}
          priority
          unoptimized
          className="size-5 shrink-0"
        />
        <span className="font-mono text-[13px] font-medium tracking-tight text-foreground">
          Post Maker
        </span>
        {appVersion ? (
          <Badge
            variant="outline"
            className="h-4.5 rounded-md border-border bg-surface-elevated px-1.5 font-mono text-[10px] leading-none font-normal tracking-tight text-on-surface-muted"
          >
            v{appVersion}
          </Badge>
        ) : null}
      </Link>

      <div className="flex items-center gap-1.5 sm:gap-2">
        <nav
          aria-label="Resources"
          className="hidden items-center gap-1 sm:flex"
        >
          {RESOURCE_LINKS.map((link) => (
            <a
              key={link.label}
              href={link.href}
              target="_blank"
              rel="noreferrer"
              className="inline-flex h-7 items-center gap-1 rounded-md px-2 font-mono text-xs text-muted-foreground transition-colors hover:bg-muted hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring/50 focus-visible:outline-none"
            >
              {link.label}
              <ArrowUpRight aria-hidden="true" className="size-3 opacity-60" />
            </a>
          ))}
        </nav>
      </div>
    </header>
  );
}

export default LoginHeader;
