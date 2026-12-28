import { SignIn, SignUp } from "@clerk/nextjs";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { workspaceReturn } from "@/lib/auth-navigation";

export function AuthPage({mode, next}: {mode: "sign-in" | "sign-up"; next?: unknown}) {
  const target = workspaceReturn(next);
  const query = "?next=" + encodeURIComponent(target);
  const enabled = process.env.NEXT_PUBLIC_AUTH_ENABLED === "true";
  const back = target.includes("return=pool") ? "/" : target;
  return <div className="min-h-dvh bg-[#f4f6f1] text-[#131713]">
    <header className="flex items-center justify-between px-6 py-4 bg-[#131713] text-white">
      <Link href="/" className="text-3xl font-bold tracking-tighter">kootu<span className="text-[#c2f542]">.</span></Link>
      <Link href={back} className="inline-flex items-center gap-2 text-sm"><ArrowLeft size={17}/> Back</Link>
    </header>
    <main id="authentication" className="mx-auto max-w-[470px] px-4 py-10">
      <section className="auth-form-panel" aria-label={mode === "sign-in" ? "Sign in" : "Create an account"}>
        {!enabled ? <p role="status" className="p-6">This local demo uses guest sessions. <Link href="/">Return to Kootu</Link>.</p> :
        mode === "sign-in" ? <SignIn routing="hash" signUpUrl={`/sign-up${query}`} forceRedirectUrl={target} signUpForceRedirectUrl={target} /> :
        <SignUp routing="hash" signInUrl={`/sign-in${query}`} forceRedirectUrl={target} signInForceRedirectUrl={target} />}
      </section>
      <p className="mt-5 text-center text-sm text-[#475347]">Keep your sign-in code private. Other riders only need the group code shown after everyone agrees.</p>
    </main>
  </div>;
}
