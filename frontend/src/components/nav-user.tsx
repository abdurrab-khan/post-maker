"use client";

import { useRouter } from "next/navigation";
import {
  BellIcon,
  CircleAlertIcon,
  CircleUserRoundIcon,
  CreditCardIcon,
  EllipsisVerticalIcon,
  LogOutIcon,
  RefreshCwIcon,
} from "lucide-react";

import api from "@/api/axios";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from "@/components/ui/sidebar";
import { Skeleton } from "@/components/ui/skeleton";
import { useUser } from "@/hooks/use-user";
import { useUserStore } from "@/providers";
import getQueryClient from "@/providers/queryClient";
import { toast } from "./ui/toast";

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

function NavUserSkeleton() {
  return (
    <SidebarMenu>
      <SidebarMenuItem>
        <div
          role="status"
          aria-busy="true"
          aria-label="Loading account"
          className="flex h-12 items-center gap-2 rounded-md p-2 group-data-[collapsible=icon]:size-8 group-data-[collapsible=icon]:justify-center group-data-[collapsible=icon]:p-2"
        >
          <Skeleton className="size-8 shrink-0 rounded-lg" />
          <div className="grid flex-1 gap-1.5 group-data-[collapsible=icon]:hidden">
            <Skeleton className="h-3.5 w-28 max-w-full" />
            <Skeleton className="h-3 w-20 max-w-full" />
          </div>
          <Skeleton className="size-4 shrink-0 rounded-sm group-data-[collapsible=icon]:hidden" />
        </div>
      </SidebarMenuItem>
    </SidebarMenu>
  );
}

function NavUserError({
  isCollapsed,
  isRetrying,
  onRetry,
}: {
  isCollapsed: boolean;
  isRetrying: boolean;
  onRetry: () => void;
}) {
  if (isCollapsed) {
    return (
      <SidebarMenu>
        <SidebarMenuItem>
          <SidebarMenuButton
            size="lg"
            tooltip="Couldn't load profile. Click to retry."
            aria-label="Couldn't load profile. Retry."
            className="justify-center text-destructive hover:bg-destructive/10 hover:text-destructive"
            disabled={isRetrying}
            onClick={onRetry}
          >
            <CircleAlertIcon
              className={isRetrying ? "animate-pulse" : undefined}
            />
          </SidebarMenuButton>
        </SidebarMenuItem>
      </SidebarMenu>
    );
  }

  return (
    <SidebarMenu>
      <SidebarMenuItem>
        <Alert variant="destructive" className="bg-sidebar p-2">
          <CircleAlertIcon />
          <AlertTitle className="text-xs">
            Couldn&apos;t load profile
          </AlertTitle>
          <AlertDescription className="text-xs">
            <p>Check your connection and try again.</p>
            <Button
              variant="outline"
              size="xs"
              className="mt-2"
              disabled={isRetrying}
              onClick={onRetry}
            >
              <RefreshCwIcon
                className={isRetrying ? "animate-spin" : undefined}
              />
              {isRetrying ? "Retrying..." : "Retry"}
            </Button>
          </AlertDescription>
        </Alert>
      </SidebarMenuItem>
    </SidebarMenu>
  );
}

export function NavUser() {
  const router = useRouter();
  const { isMobile, state } = useSidebar();
  const clearUser = useUserStore((state) => state.clearUser);
  const { data: user, isError, isFetching, isPending, refetch } = useUser();

  const handleLogout = async () => {
    const logout = api.post("/auth/logout").finally(() => {
      getQueryClient().clear();
      clearUser();
      router.replace("/login");
    });
    toast.promise(logout, {
      loading: "Logging out...",
      success: () => "Logged out successfully.",
      error: "Failed to log out. Please try again.",
    });
  };

  if (isPending) {
    return <NavUserSkeleton />;
  }

  if (isError || !user) {
    return (
      <NavUserError
        isCollapsed={state === "collapsed" && !isMobile}
        isRetrying={isFetching}
        onRetry={() => void refetch()}
      />
    );
  }

  const initials = getInitials(user.name || user.userName);

  return (
    <SidebarMenu>
      <SidebarMenuItem>
        <DropdownMenu>
          <DropdownMenuTrigger
            render={
              <SidebarMenuButton size="lg" className="aria-expanded:bg-muted" />
            }
          >
            <Avatar className="size-8 rounded-lg grayscale">
              <AvatarImage src={user.profileImageUrl} alt={user.name} />
              <AvatarFallback className="rounded-lg">{initials}</AvatarFallback>
            </Avatar>
            <div className="grid flex-1 text-left text-sm leading-tight">
              <span className="truncate font-medium">{user.name}</span>
              <span className="truncate text-xs text-foreground/70">
                {user.userName}
              </span>
            </div>
            <EllipsisVerticalIcon className="ml-auto size-4" />
          </DropdownMenuTrigger>
          <DropdownMenuContent
            className="min-w-56"
            side={isMobile ? "bottom" : "right"}
            align="end"
            sideOffset={4}
          >
            <DropdownMenuGroup>
              <DropdownMenuLabel className="p-0 font-normal">
                <div className="flex items-center gap-2 px-1 py-1.5 text-left text-sm">
                  <Avatar className="size-8">
                    <AvatarImage
                      src={user.profileImageUrl}
                      alt={user.userName}
                    />
                    <AvatarFallback className="rounded-lg">
                      {initials}
                    </AvatarFallback>
                  </Avatar>
                  <div className="grid flex-1 text-left text-sm leading-tight">
                    <span className="truncate font-medium">{user.name}</span>
                    <span className="truncate text-xs text-muted-foreground">
                      {user.userName}
                    </span>
                  </div>
                </div>
              </DropdownMenuLabel>
            </DropdownMenuGroup>
            <DropdownMenuSeparator />
            <DropdownMenuGroup>
              <DropdownMenuItem>
                <CircleUserRoundIcon />
                Account
              </DropdownMenuItem>
              <DropdownMenuItem>
                <CreditCardIcon />
                Billing
              </DropdownMenuItem>
              <DropdownMenuItem>
                <BellIcon />
                Notifications
              </DropdownMenuItem>
            </DropdownMenuGroup>
            <DropdownMenuSeparator />
            <DropdownMenuItem onClick={handleLogout}>
              <LogOutIcon />
              Log out
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </SidebarMenuItem>
    </SidebarMenu>
  );
}
