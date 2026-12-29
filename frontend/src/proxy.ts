import { NextRequest, NextResponse, ProxyConfig } from "next/server";

const publicRoutes = new Set(["/login"]);
const privateRoutes = new Set(["/dashboard", "/profile", "/settings"]);

export function proxy(request: NextRequest) {
  const pathName = request.nextUrl.pathname;
  const accessToken = request.cookies.get("access_token");

  // Handle private routes, no access_token redirect to "/login" page
  if (
    privateRoutes.has(pathName) &&
    (!accessToken || accessToken.value === "")
  ) {
    return NextResponse.redirect(new URL("/login", request.url));
  }

  // Handle public routes, access_token try to redirect to "/dashboard" page
  if (publicRoutes.has(pathName) && accessToken && accessToken.value !== "") {
    return NextResponse.redirect(new URL("/dashboard", request.url));
  }

  return NextResponse.next();
}

export const config: ProxyConfig = {
  matcher: [
    "/((?!_next/static|_next/image|favicon.ico|site.webmanifest|manifest.webmanifest).*)",
  ],
};
