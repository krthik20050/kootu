from release_check import blockers


def test_release_rejects_local_pilot():
    valid = dict(
        APP_ENV="production",
        DATABASE_URL="postgresql://db.example/kootu",
        FRONTEND_URL="https://kootu.example",
        NEXT_PUBLIC_API_URL="https://api.kootu.example",
        CLERK_ISSUER="https://id.kootu.example",
        NEXT_PUBLIC_AUTH_ENABLED="true",
        NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY="pk_live_example",
        CLERK_SECRET_KEY="sk_live_example",
        GEOAPIFY_API_KEY="example",
        AVIATIONSTACK_API_KEY="example",
    )
    assert blockers(valid) == []
    for key, bad in (
        ("CLERK_ISSUER", "https://example.clerk.accounts.dev"),
        ("CLERK_SECRET_KEY", "sk_test_example"),
        ("NEXT_PUBLIC_POOL_DEMO", "true"),
        ("NEXT_PUBLIC_API_URL", "http://127.0.0.1:8125"),
        ("DATABASE_URL", ""),
        ("NEXT_PUBLIC_LOCAL_PILOT", "true"),
    ):
        assert blockers({**valid, key: bad}) == [key]
