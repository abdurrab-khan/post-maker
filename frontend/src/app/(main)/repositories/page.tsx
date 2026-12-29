import { SiteHeader } from "@/components/site-header";
import { SidebarInset } from "@/components/ui/sidebar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Repositories",
};

function Page() {
  return (
    <SidebarInset>
      <SiteHeader pageTitle="Repositories" />
    </SidebarInset>
  );
}

export default Page;
