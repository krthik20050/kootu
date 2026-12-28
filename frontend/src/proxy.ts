import { clerkMiddleware } from "@clerk/nextjs/server";
import { NextResponse, type NextRequest, type NextFetchEvent } from "next/server";

const clerk = clerkMiddleware();
export default async function proxy(request: NextRequest, event: NextFetchEvent) {
  if (process.env.NEXT_PUBLIC_AUTH_ENABLED !== "true") return NextResponse.next();
  const response = await clerk(request, event);
  // Next normalises 127.0.0.1 to localhost in the URL Clerk rewrites to itself.
  // Avoid a second HTTP request to our own proxy. Keep Clerk's session headers.
  if (process.env.NEXT_PUBLIC_LOCAL_PILOT === "true" && response instanceof Response
      && request.headers.get("host") === "127.0.0.1:3322") {
    const target = response.headers.get("x-middleware-rewrite");
    const url = new URL(request.url);
    if (target && target === "http://localhost:3322" + url.pathname + url.search) {
      response.headers.delete("x-middleware-rewrite");
      response.headers.set("x-middleware-next", "1");
    }
  }
  return response;
}

// The external backend verifies Bearer tokens itself. Keep its upload stream out
// of Clerk middleware so large PDFs do not encounter middleware body limits.
export const config = { matcher: ["/((?!api/backend(?:/|$)|_next|[^?]*\\.(?:html?|css|js(?!on)|jpe?g|webp|png|gif|svg|ico|ttf|woff2?)).*)"] };
