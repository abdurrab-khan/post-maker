"use client";

import { CircleAlertIcon, RefreshCwIcon } from "lucide-react";

import {
  Alert,
  AlertAction,
  AlertDescription,
  AlertTitle,
} from "@/components/ui/alert";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useUser } from "@/hooks/use-user";

function getInitials(name: string) {
  return (
    name
      .trim()
      .split(/\s+/)
      .slice(0, 2)
      .map((part) => part[0])
      .join("")
      .toUpperCase() || "U"
  );
}

function UserSkeleton() {
  return (
    <Card
      role="status"
      aria-busy="true"
      aria-label="Loading user details"
      className="max-w-xl"
    >
      <CardHeader>
        <Skeleton className="h-5 w-28" />
        <Skeleton className="h-4 w-52 max-w-full" />
      </CardHeader>
      <CardContent className="flex items-center gap-3">
        <Skeleton className="size-10 shrink-0 rounded-full" />
        <div className="grid flex-1 gap-2">
          <Skeleton className="h-4 w-36 max-w-full" />
          <Skeleton className="h-3 w-24 max-w-full" />
        </div>
      </CardContent>
    </Card>
  );
}

function UserError({
  isRetrying,
  onRetry,
}: {
  isRetrying: boolean;
  onRetry: () => void;
}) {
  return (
    <Alert variant="destructive" className="max-w-xl bg-card p-4">
      <CircleAlertIcon />
      <AlertTitle>Couldn&apos;t load user details</AlertTitle>
      <AlertDescription>
        Something went wrong while fetching your profile. Check your connection
        and try again.
      </AlertDescription>
      <AlertAction>
        <Button
          variant="outline"
          size="sm"
          disabled={isRetrying}
          onClick={onRetry}
        >
          <RefreshCwIcon className={isRetrying ? "animate-spin" : undefined} />
          {isRetrying ? "Retrying..." : "Retry"}
        </Button>
      </AlertAction>
    </Alert>
  );
}

function User() {
  const { data: user, isError, isFetching, isPending, refetch } = useUser();

  if (isPending) {
    return <UserSkeleton />;
  }

  if (isError || !user) {
    return <UserError isRetrying={isFetching} onRetry={() => void refetch()} />;
  }

  return (
    <Card className="max-w-xl">
      <CardHeader>
        <CardTitle>User Info</CardTitle>
        <CardDescription>Your connected GitHub profile.</CardDescription>
      </CardHeader>
      <CardContent className="flex items-center gap-3">
        <Avatar size="lg">
          <AvatarImage src={user.profileImageUrl} alt={user.name} />
          <AvatarFallback>
            {getInitials(user.name || user.userName)}
          </AvatarFallback>
        </Avatar>
        <div className="min-w-0">
          <p className="truncate font-medium">{user.name}</p>
          <p className="truncate text-sm text-muted-foreground">
            @{user.userName}
          </p>
        </div>
      </CardContent>
    </Card>
  );
}

export default User;
