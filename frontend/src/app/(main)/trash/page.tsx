import { SiteHeader } from "@/components/site-header";
import { SidebarInset } from "@/components/ui/sidebar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Trash",
};

function Trash() {
  return (
    <SidebarInset>
      <SiteHeader pageTitle="Trash" />
    </SidebarInset>
  );
}

export default Trash;
