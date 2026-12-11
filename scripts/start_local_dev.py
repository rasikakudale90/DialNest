"""Start local DialNest API (8000) + Web (3000) wired together for manual browser testing."""

from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.request
from datetime import UTC, datetime, timedelta
from pathlib import Path

import jwt

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "apps" / "web"
LOCAL_DIR = ROOT / "local_storage"
DB_PATH = LOCAL_DIR / "dialnest_local.db"
TEST_JWT_SECRET = "local-test-only-change-in-non-local-env-min-32-chars"
TEST_ISSUER = "https://your-project-ref.supabase.co/auth/v1"


def _wait_http(url: str, timeout: float = 30.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as resp:
                if resp.status < 500:
                    return
        except Exception:
            pass
        time.sleep(0.4)
    raise RuntimeError(f"Timed out waiting for {url}")


def main() -> int:
    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    storage_dir = LOCAL_DIR / "recordings"
    storage_dir.mkdir(parents=True, exist_ok=True)

    api_env = os.environ.copy()
    api_env.update(
        {
            "APP_ENV": "local",
            "DATABASE_URL": f"sqlite+pysqlite:///{DB_PATH.as_posix()}",
            "STORAGE_PROVIDER": "local",
            "STORAGE_LOCAL_DIR": str(storage_dir),
            "AUTH_ALLOW_LOCAL_HS256": "true",
            "AUTH_JWT_SECRET": TEST_JWT_SECRET,
            "AUTH_ISSUER_URL": TEST_ISSUER,
            "AUTH_JWT_AUDIENCE": "authenticated",
            "CORS_ALLOWED_ORIGINS": "http://localhost:3000,http://127.0.0.1:3000",
            "AI_PROVIDER": "mock",
            "EMAIL_PROVIDER": "console",
            "RATE_LIMIT_ENABLED": "false",
        }
    )

    init_code = (
        "from dialnest_api.core.config import get_settings;"
        "from dialnest_api.infrastructure.db import create_db_engine;"
        "from dialnest_api.infrastructure.models import Base;"
        "import dialnest_api.infrastructure.models_crm;"
        "import dialnest_api.infrastructure.models_recordings;"
        "import dialnest_api.infrastructure.models_ops;"
        "import dialnest_api.infrastructure.models_governance;"
        "eng = create_db_engine(get_settings());"
        "Base.metadata.create_all(eng)"
    )
    subprocess.run([sys.executable, "-c", init_code], env=api_env, check=True)

    now = datetime.now(UTC)
    dev_jwt = jwt.encode(
        {
            "sub": "local-owner-rasika",
            "email": "rasika@dialnest.in",
            "user_metadata": {"full_name": "Rasika Babe"},
            "iss": TEST_ISSUER,
            "aud": "authenticated",
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(hours=24)).timestamp()),
        },
        TEST_JWT_SECRET,
        algorithm="HS256",
    )

    api_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "dialnest_api.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            "8000",
        ],
        cwd=str(ROOT),
        env=api_env,
    )
    web_env = os.environ.copy()
    web_env["NEXT_PUBLIC_API_BASE_URL"] = "http://localhost:8000"
    web_env["LOCAL_DEV_AUTH"] = "true"
    web_env["AUTH_JWT_SECRET"] = TEST_JWT_SECRET
    web_env["AUTH_ISSUER_URL"] = TEST_ISSUER
    web_proc = subprocess.Popen(
        [
            "node",
            "node_modules/next/dist/bin/next",
            "start",
            "--hostname",
            "127.0.0.1",
            "--port",
            "3000",
        ],
        cwd=str(WEB_DIR),
        env=web_env,
    )

    _wait_http("http://127.0.0.1:8000/api/v1/health/live", timeout=30)
    _wait_http("http://127.0.0.1:3000/", timeout=30)

    print("LOCAL_WEB_URL=http://localhost:3000", flush=True)
    print("LOCAL_API_URL=http://localhost:8000/api/v1/docs", flush=True)
    print(f"DEV_JWT={dev_jwt}", flush=True)

    try:
        while api_proc.poll() is None and web_proc.poll() is None:
            time.sleep(1)
    finally:
        api_proc.terminate()
        web_proc.terminate()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
