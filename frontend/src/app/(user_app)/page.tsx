import { Pool } from "./pool";

export default async function Home({ searchParams }: { searchParams: Promise<{ shared?: string }> }) {
  const auth = process.env.NEXT_PUBLIC_AUTH_ENABLED === "true";
  const demo = !auth && process.env.NEXT_PUBLIC_POOL_DEMO === "true"
    && process.env.NEXT_PUBLIC_API_URL === "http://127.0.0.1:8126";
  return <Pool auth={auth} demo={demo} practice={demo && (await searchParams).shared !== "1"} />;
}
