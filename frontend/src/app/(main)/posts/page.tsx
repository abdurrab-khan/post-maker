import { SiteHeader } from "@/components/site-header";
import { SidebarInset } from "@/components/ui/sidebar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Posts",
};

function Page() {
  return (
    <SidebarInset>
      <SiteHeader pageTitle="Posts" />
    </SidebarInset>
  );
}

export default Page;
