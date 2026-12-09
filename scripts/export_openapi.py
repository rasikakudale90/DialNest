"""Export deterministic OpenAPI specification into packages/contracts/openapi.json."""

from __future__ import annotations

import json
import os
from pathlib import Path

os.environ.setdefault("APP_ENV", "test")

from dialnest_api.core.config import Settings  # noqa: E402
from dialnest_api.main import create_app  # noqa: E402


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    target = root / "packages" / "contracts" / "openapi.json"
    target.parent.mkdir(parents=True, exist_ok=True)

    app = create_app(Settings(APP_ENV="test"))
    schema = app.openapi()
    target.write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Exported OpenAPI schema to {target}")


if __name__ == "__main__":
    main()
