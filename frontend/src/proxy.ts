import { errors, jwtVerify } from "jose";
import { NextRequest, NextResponse, ProxyConfig } from "next/server";

const secret = new TextEncoder().encode(process.env.JWT_SECRET);

const isValidToken = async (token: string) => {
  try {
    await jwtVerify(token, secret, {
      algorithms: ["HS256"],
      requiredClaims: ["exp"],
    });
    return true;
  } catch (err) {
    if (err instanceof errors.JWTExpired) {
      return true;
    }
    return false;
  }
};

const publicRoutes = new Set(["/login"]);
const privateRoutes = new Set(["/dashboard", "/profile", "/settings"]);

export async function proxy(request: NextRequest) {
  const pathName = request.nextUrl.pathname;
  const accessToken = request.cookies.get("access_token")?.value;

  // Handling the redirects based on the access_token validity and the route type (public/private)
  if (privateRoutes.has(pathName) || publicRoutes.has(pathName)) {
    const isValid = accessToken ? await isValidToken(accessToken) : false;

    // If the user is trying to access a private route without a valid token, redirect them to the login page.
    if (privateRoutes.has(pathName) && !isValid) {
      return NextResponse.redirect(new URL("/login", request.url));
    }

    // If the user is trying to access a public route (like login) with a valid token, redirect them to the dashboard.
    if (publicRoutes.has(pathName) && isValid) {
      return NextResponse.redirect(new URL("/dashboard", request.url));
    }
  }

  return NextResponse.next();
}

export const config: ProxyConfig = {
  matcher: [
    "/((?!_next/static|_next/image|favicon.ico|site.webmanifest|manifest.webmanifest).*)",
  ],
};
