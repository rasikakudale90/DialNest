"""Boot DialNest API + Next.js web server and run Playwright E2E tests."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "apps" / "web"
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
    e2e_base = ROOT / "local_storage"
    e2e_base.mkdir(parents=True, exist_ok=True)
    tmpdir = Path(tempfile.mkdtemp(prefix="dialnest-web-e2e-", dir=str(e2e_base)))
    db_path = tmpdir / "e2e.db"
    storage_dir = tmpdir / "storage"
    storage_dir.mkdir(parents=True, exist_ok=True)

    api_env = os.environ.copy()
    api_env.update(
        {
            "APP_ENV": "test",
            "DATABASE_URL": f"sqlite+pysqlite:///{db_path.as_posix()}",
            "STORAGE_PROVIDER": "local",
            "STORAGE_LOCAL_DIR": str(storage_dir),
            "AUTH_ALLOW_LOCAL_HS256": "true",
            "AUTH_JWT_SECRET": TEST_JWT_SECRET,
            "AUTH_ISSUER_URL": TEST_ISSUER,
            "AUTH_JWT_AUDIENCE": "authenticated",
            "CORS_ALLOWED_ORIGINS": "http://127.0.0.1:3000,http://localhost:3000",
            "AI_PROVIDER": "mock",
            "EMAIL_PROVIDER": "console",
            "RATE_LIMIT_ENABLED": "false",
        }
    )

    # Create SQLite tables cleanly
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
    web_env.update(
        {
            "NEXT_PUBLIC_API_BASE_URL": "http://127.0.0.1:8000",
            "LOCAL_DEV_AUTH": "true",
            "AUTH_JWT_SECRET": TEST_JWT_SECRET,
            "AUTH_ISSUER_URL": TEST_ISSUER,
            "TEMP": str(tmpdir),
            "TMP": str(tmpdir),
        }
    )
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

    try:
        _wait_http("http://127.0.0.1:8000/api/v1/health/live", timeout=30)
        _wait_http("http://127.0.0.1:3000/", timeout=30)
        res = subprocess.run(
            ["node", "node_modules/@playwright/test/cli.js", "test"],
            cwd=str(WEB_DIR),
            env=web_env,
            check=False,
        )
        return res.returncode
    finally:
        api_proc.terminate()
        web_proc.terminate()
        api_proc.wait(timeout=5)
        web_proc.wait(timeout=5)
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
