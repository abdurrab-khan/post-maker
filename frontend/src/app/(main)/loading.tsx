import { SidebarInset } from "@/components/ui/sidebar";
import { Skeleton } from "@/components/ui/skeleton";

function HeaderSkeleton() {
  return (
    <div className="flex h-(--header-height) shrink-0 items-center gap-2 border-b px-4 lg:px-6">
      <Skeleton className="size-7 rounded-md" />
      <Skeleton className="mx-2 h-4 w-px rounded-none" />
      <Skeleton className="h-4 w-28" />
    </div>
  );
}

function CardsSkeleton() {
  return (
    <div className="grid grid-cols-1 gap-4 px-4 lg:px-6 @xl/main:grid-cols-2 @5xl/main:grid-cols-4">
      {Array.from({ length: 4 }).map((_, i) => (
        <div key={i} className="rounded-xl border bg-card p-6 shadow-xs">
          <div className="flex items-start justify-between gap-2">
            <div className="grid gap-2">
              <Skeleton className="h-3.5 w-24" />
              <Skeleton className="h-8 w-28" />
            </div>
            <Skeleton className="h-5 w-16 rounded-full" />
          </div>
          <div className="mt-6 grid gap-2">
            <Skeleton className="h-4 w-36 max-w-full" />
            <Skeleton className="h-3.5 w-44 max-w-full" />
          </div>
        </div>
      ))}
    </div>
  );
}

function TableSkeleton() {
  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between gap-2 px-4 lg:px-6">
        <Skeleton className="h-8 w-32 @4xl/main:hidden" />
        <Skeleton className="hidden h-9 w-96 rounded-lg @4xl/main:block" />
        <div className="flex items-center gap-2">
          <Skeleton className="h-8 w-24" />
          <Skeleton className="h-8 w-28" />
        </div>
      </div>

      <div className="px-4 lg:px-6">
        <div className="overflow-hidden rounded-lg border">
          <div className="flex h-10 items-center gap-4 border-b bg-muted px-3">
            {Array.from({ length: 6 }).map((_, i) => (
              <Skeleton key={i} className="h-3.5 flex-1" />
            ))}
          </div>
          {Array.from({ length: 10 }).map((_, row) => (
            <div
              key={row}
              className="flex h-13 items-center gap-4 border-b px-3 last:border-b-0"
            >
              {Array.from({ length: 6 }).map((_, cell) => (
                <Skeleton key={cell} className="h-4 flex-1" />
              ))}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default function Loading() {
  return (
    <SidebarInset>
      <HeaderSkeleton />
      <div className="flex flex-1 flex-col">
        <div className="@container/main flex flex-1 flex-col gap-2">
          <div className="flex flex-col gap-4 py-4 md:gap-6 md:py-6">
            <CardsSkeleton />
            <TableSkeleton />
          </div>
        </div>
      </div>
    </SidebarInset>
  );
}
