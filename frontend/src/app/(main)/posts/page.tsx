import { SiteHeader } from "@/components/site-header";
import { SidebarInset } from "@/components/ui/sidebar";

function Page() {
  return (
    <SidebarInset>
      <SiteHeader pageTitle="Posts" />
    </SidebarInset>
  );
}

export default Page;
