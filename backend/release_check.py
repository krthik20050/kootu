"""Check launch configuration without logging values or contacting providers."""

import os
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import dotenv_values


def https(value):
    try:
        parsed = urlsplit(value)
        return (
            parsed.scheme == "https"
            and parsed.hostname
            and "." in parsed.hostname
            and parsed.hostname not in {"127.0.0.1", "0.0.0.0"}
            and not (parsed.username or parsed.password or parsed.query or parsed.fragment)
            and parsed.path in {"", "/"}
        )
    except ValueError:
        return False


def blockers(env):
    def val(key):
        return (env.get(key) or "").strip()

    checks = {
        "APP_ENV": val("APP_ENV") == "production",
        "DATABASE_URL": val("DATABASE_URL").startswith(("postgresql://", "postgresql+psycopg://")),
        "NEXT_PUBLIC_AUTH_ENABLED": val("NEXT_PUBLIC_AUTH_ENABLED") == "true",
        "NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY": val("NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY").startswith(
            "pk_live_"
        ),
        "CLERK_SECRET_KEY": val("CLERK_SECRET_KEY").startswith("sk_live_"),
        "CLERK_ISSUER": https(val("CLERK_ISSUER"))
        and not val("CLERK_ISSUER").lower().rstrip("/").endswith(".accounts.dev"),
        "FRONTEND_URL": https(val("FRONTEND_URL")),
        "NEXT_PUBLIC_API_URL": https(val("NEXT_PUBLIC_API_URL")),
        "GEOAPIFY_API_KEY": bool(val("GEOAPIFY_API_KEY")),
        "AVIATIONSTACK_API_KEY": bool(val("AVIATIONSTACK_API_KEY")),
    }
    for key in (
        "NEXT_PUBLIC_POOL_DEMO",
        "NEXT_PUBLIC_LOCAL_PILOT",
        "NEXT_PUBLIC_DEMO_PROVIDERS",
        "KOOTU_DEMO_PROVIDERS",
        "KOOTU_GUEST_BUILD",
    ):
        checks[key] = val(key) in {"", "false"}
    return [key for key, valid in checks.items() if not valid]


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    failed = blockers(
        {
            **dotenv_values(root / "backend/.env", interpolate=False),
            **dotenv_values(root / "frontend/.env.local", interpolate=False),
            **os.environ,
        }
    )
    if failed:
        raise SystemExit("Release blocked by configuration of " + ", ".join(failed))
    print("Static checks passed. Verify /ready, sign-in, SMS, providers and launch approvals.")
