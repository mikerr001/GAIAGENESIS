"""Safe JSON-over-stdin/stdout subprocess boundary for external model adapters.

No shell is used. The command and working directory must be explicitly
configured by the caller; this module never downloads or installs upstream code.
"""
from __future__ import annotations

import json
import math
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence

from .contracts import validate_request, validate_result


class AdapterExecutionError(RuntimeError):
    """An external adapter failed to satisfy the runner protocol."""


@dataclass(frozen=True)
class ProcessAdapter:
    adapter_id: str
    adapter_version: str
    command: tuple[str, ...]
    timeout_seconds: float = 120.0
    cwd: Path | None = None

    def __post_init__(self) -> None:
        if not self.adapter_id.strip():
            raise ValueError("adapter_id must be non-empty")
        if not self.adapter_version.strip():
            raise ValueError("adapter_version must be non-empty")
        if not self.command or any(not part for part in self.command):
            raise ValueError("command must be a non-empty argument sequence")
        if not math.isfinite(self.timeout_seconds) or self.timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be finite and positive")

    def run(self, request: dict) -> dict:
        validate_request(request)
        payload = json.dumps(request, sort_keys=True, separators=(",", ":"))
        effective_timeout = self.timeout_seconds
        config = request.get("params", {}).get("config")
        if isinstance(config, dict) and "timeout_seconds" in config:
            requested_timeout = config["timeout_seconds"]
            if isinstance(requested_timeout, bool) or not isinstance(requested_timeout, (int, float)) or not math.isfinite(requested_timeout) or requested_timeout <= 0:
                raise AdapterExecutionError("request config.timeout_seconds must be a finite positive number")
            effective_timeout = min(effective_timeout, float(requested_timeout))
        try:
            completed = subprocess.run(
                list(self.command),
                input=payload,
                text=True,
                capture_output=True,
                cwd=str(self.cwd) if self.cwd is not None else None,
                timeout=effective_timeout,
                check=False,
                shell=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise AdapterExecutionError(
                f"adapter {self.adapter_id} timed out after {effective_timeout}s"
            ) from exc
        except OSError as exc:
            raise AdapterExecutionError(f"adapter {self.adapter_id} could not start: {exc}") from exc

        if completed.returncode != 0:
            detail = completed.stderr.strip()[:2000]
            raise AdapterExecutionError(
                f"adapter {self.adapter_id} exited {completed.returncode}: {detail}"
            )
        try:
            result = json.loads(completed.stdout)
        except json.JSONDecodeError as exc:
            raise AdapterExecutionError("adapter stdout was not one valid JSON document") from exc
        try:
            return validate_result(result, expected_run_id=request["run_id"])
        except ValueError as exc:
            raise AdapterExecutionError(f"adapter result violated contract: {exc}") from exc
