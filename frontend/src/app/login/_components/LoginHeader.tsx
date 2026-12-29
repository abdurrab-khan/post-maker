import Image from "next/image";
import Link from "next/link";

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
    <header className="relative z-10 flex shrink-0 items-center justify-between gap-3 px-4 py-4 sm:px-6">
      <Link
        href="/"
        className="flex min-w-0 items-center gap-2 rounded-md outline-none focus-visible:ring-2 focus-visible:ring-ring/50"
      >
        <Image
          alt=""
          preload
          width={28}
          height={28}
          unoptimized
          src="/logo-mark.svg"
          className="size-7 shrink-0 rounded-md border border-border"
        />
        <span className="font-heading text-headline-md text-foreground">
          Post Maker
        </span>
        {appVersion ? (
          <span className="inline-flex items-center rounded-sm border border-border bg-surface px-2 py-1 text-xs leading-4 tracking-[0.1px] text-muted-foreground">
            v{appVersion}
          </span>
        ) : null}
      </Link>

      <div className="flex items-center gap-3 sm:gap-4">
        <nav
          aria-label="Resources"
          className="hidden items-center gap-4 sm:flex"
        >
          {RESOURCE_LINKS.map((link) => (
            <a
              key={link.label}
              href={link.href}
              target="_blank"
              rel="noreferrer"
              className="text-[13px] leading-4.5 font-medium text-muted-foreground transition-colors duration-150 hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring/50 focus-visible:outline-none"
            >
              {link.label}
            </a>
          ))}
        </nav>
      </div>
    </header>
  );
}

export default LoginHeader;
