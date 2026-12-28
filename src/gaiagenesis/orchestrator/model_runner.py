"""Run a registered model through its pinned, allow-listed subprocess adapter."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from gaiagenesis.adapters.process import ProcessAdapter
from gaiagenesis.models.registry import get_model


def run_registered_model(
    model_id: str,
    request: dict[str, Any],
    *,
    timeout_seconds: float = 120.0,
    repository_root: str | Path | None = None,
) -> dict[str, Any]:
    """Execute one registered adapter without allowing request-controlled commands."""
    descriptor = get_model(model_id)
    adapter_path = descriptor["adapter_path"]
    if not adapter_path:
        raise ValueError(f"Model {model_id!r} is analytical-core-only and has no subprocess adapter.")
    root = Path(repository_root).resolve() if repository_root is not None else Path(__file__).resolve().parents[3]
    script = (root / adapter_path).resolve()
    if not script.is_relative_to(root) or not script.is_file():
        raise RuntimeError(f"Registered adapter script is missing or outside the repository: {adapter_path}")
    adapter = ProcessAdapter(
        adapter_id=model_id,
        adapter_version="0.1.0",
        command=(sys.executable, str(script)),
        timeout_seconds=timeout_seconds,
        cwd=root,
    )
    return adapter.run(request)
