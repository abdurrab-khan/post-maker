import { SiteHeader } from "@/components/site-header";
import { SidebarInset } from "@/components/ui/sidebar";

function Page() {
  return (
    <SidebarInset>
      <SiteHeader pageTitle="Repositories" />
    </SidebarInset>
  );
}

export default Page;
