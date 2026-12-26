import { NextRequest, NextResponse, ProxyConfig } from "next/server";

export function proxy(request: NextRequest) {
  // console.log("Request is: ", request);
  return NextResponse.next();
}

export const config: ProxyConfig = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
