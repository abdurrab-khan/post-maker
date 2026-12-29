"use client";
import { usePathname, useRouter } from "next/navigation";
import { MailDot, Trash2, FolderGit2, LayoutDashboardIcon } from "lucide-react";
import {
  SidebarGroup,
  SidebarGroupContent,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar";

const navItems = [
  {
    title: "Dashboard",
    url: "/dashboard",
    icon: <LayoutDashboardIcon />,
  },
  {
    title: "Repositories",
    url: "/repositories",
    icon: <FolderGit2 />,
  },
  {
    title: "Posts",
    url: "/posts",
    icon: <MailDot />,
  },
  {
    title: "Trash",
    url: "/trash",
    icon: <Trash2 />,
  },
];

export function NavMain() {
  const router = useRouter();
  const pathname = usePathname();

  return (
    <SidebarGroup>
      <SidebarGroupContent className="flex flex-col gap-2">
        <SidebarMenu>
          {navItems.map((item) => (
            <SidebarMenuItem key={item.title}>
              <SidebarMenuButton
                isActive={pathname === item.url}
                tooltip={item.title}
                onClick={() => router.replace(item.url)}
              >
                {item.icon}
                <span>{item.title}</span>
              </SidebarMenuButton>
            </SidebarMenuItem>
          ))}
        </SidebarMenu>
      </SidebarGroupContent>
    </SidebarGroup>
  );
}
