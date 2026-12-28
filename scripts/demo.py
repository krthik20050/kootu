"""Run the disposable COK pilot locally. Stop both processes with Ctrl+C."""

import os
import subprocess
import sys
import webbrowser
from pathlib import Path
from time import sleep
from urllib.error import URLError
from urllib.request import urlopen

root = Path(__file__).resolve().parents[1]
backend = root / "backend"
frontend = root / "frontend"
python = backend / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
next_cli = frontend / "node_modules/next/dist/bin/next"
connected = "--connected" in sys.argv
port = 3322 if connected else 3324
api_url = f"http://127.0.0.1:{port + 4802}"
url = f"http://127.0.0.1:{port}/"


def main():
    if not python.exists() or not next_cli.exists():
        sys.exit("Install the backend virtual environment and run npm ci in frontend first.")
    env = dict(
        os.environ,
        NEXT_PUBLIC_AUTH_ENABLED="true" if connected else "false",
        NEXT_PUBLIC_API_URL=api_url,
        NEXT_PUBLIC_POOL_DEMO="false" if connected else "true",
        NEXT_PUBLIC_LOCAL_PILOT="true" if connected else "false",
        NEXT_PUBLIC_DEMO_PROVIDERS="true"
        if os.environ.get("KOOTU_DEMO_PROVIDERS") == "true"
        else "false",
        KOOTU_GUEST_BUILD="false" if connected else "true",
        NEXT_TELEMETRY_DISABLED="1",
    )
    build = frontend / ".next-guest-practice" / "BUILD_ID"
    inputs = [frontend / f for f in ("package-lock.json", "next.config.ts", ".env.local")]
    inputs.extend((frontend / "src").rglob("*"))
    cached = (
        "--built" in sys.argv
        and build.exists()
        and all(f.stat().st_mtime <= build.stat().st_mtime for f in inputs if f.is_file())
    )
    if not connected and not cached:
        subprocess.run(["node", next_cli, "build"], cwd=frontend, env=env, check=True)
    processes = []
    try:
        api = subprocess.Popen(
            [python, "connected.py" if connected else "pool_demo.py"], cwd=backend
        )
        processes.append(api)
        for _ in range(60):
            if api.poll() is not None:
                sys.exit("Demo API failed. Check the API port and configuration.")
            try:
                with urlopen(api_url + "/openapi.json", timeout=1) as response:
                    if b'"/pools"' in response.read():
                        break
            except URLError:
                sleep(0.5)
        else:
            sys.exit("Demo API did not become ready.")
        web = subprocess.Popen(
            [
                "node",
                next_cli,
                "dev" if connected else "start",
                "-H",
                "127.0.0.1",
                "-p",
                str(port),
            ],
            cwd=frontend,
            env=env,
        )
        processes.append(web)
        for _ in range(60):
            if any(child.poll() is not None for child in processes):
                sys.exit("A demo service stopped. Check the server ports.")
            try:
                with urlopen(url, timeout=10) as page:
                    if b"kootu" in page.read().lower():
                        break
            except (URLError, TimeoutError):
                sleep(0.5)
        else:
            sys.exit("Kootu did not respond. Check the startup messages above.")
        if "--open" in sys.argv:
            webbrowser.open(url)
        print(f"Open {url} in two fresh tabs. Stop with Ctrl+C.", flush=True)
        while all(child.poll() is None for child in processes):
            sleep(1)
        sys.exit("A demo service stopped. Review the messages above.")
    except KeyboardInterrupt:
        pass
    finally:
        for child in reversed(processes):
            if child.poll() is None:
                child.terminate()
            child.wait()


if __name__ == "__main__":
    main()
