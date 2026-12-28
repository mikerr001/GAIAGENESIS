"""Atomic filesystem-backed project package store."""

from __future__ import annotations

import hashlib
import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any

from gaiagenesis.projects.validation import validate_project

_PROJECT_ID = re.compile(r"^[a-z][a-z0-9_-]{2,63}$")


class ProjectStore:
    """Persist project.json packages beneath a controlled root directory.

    The store is local-first. It writes a complete JSON document to a temporary
    sibling file, flushes it, then atomically replaces project.json. It does not
    execute project content or uploaded model code.
    """

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _validate_id(project_id: str) -> None:
        if not _PROJECT_ID.fullmatch(project_id):
            raise ValueError("project_id must be a lowercase slug of 3–64 characters")

    def _project_dir(self, project_id: str) -> Path:
        self._validate_id(project_id)
        path = self.root / project_id
        if path.is_symlink():
            raise ValueError("project directory must not be a symlink")
        resolved_parent = path.parent.resolve()
        if resolved_parent != self.root:
            raise ValueError("project path escapes the configured root")
        return path

    @staticmethod
    def _encode(project: dict[str, Any]) -> tuple[bytes, str]:
        validate_project(project)
        payload = (json.dumps(project, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
        return payload, hashlib.sha256(payload).hexdigest()

    def create(self, project: dict[str, Any]) -> str:
        """Create a new project package and return its content SHA-256."""
        payload, digest = self._encode(project)
        project_dir = self._project_dir(project["project_id"])
        project_dir.mkdir(mode=0o700)
        try:
            self._atomic_write(project_dir / "project.json", payload)
        except Exception:
            try:
                project_dir.rmdir()
            except OSError:
                pass
            raise
        return digest

    def save(self, project: dict[str, Any]) -> str:
        """Atomically replace an existing package after full validation."""
        payload, digest = self._encode(project)
        project_dir = self._project_dir(project["project_id"])
        if not project_dir.is_dir():
            raise FileNotFoundError(f"project does not exist: {project['project_id']}")
        self._atomic_write(project_dir / "project.json", payload)
        return digest

    def load(self, project_id: str) -> dict[str, Any]:
        """Load and revalidate a project package."""
        project_dir = self._project_dir(project_id)
        path = project_dir / "project.json"
        if path.is_symlink():
            raise ValueError("project manifest must not be a symlink")
        project = json.loads(path.read_text(encoding="utf-8"))
        validate_project(project)
        if project["project_id"] != project_id:
            raise ValueError("project manifest ID does not match its directory")
        return project

    @staticmethod
    def _atomic_write(destination: Path, payload: bytes) -> None:
        fd, temporary_name = tempfile.mkstemp(prefix=".project-", suffix=".tmp", dir=destination.parent)
        temporary = Path(temporary_name)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, destination)
        except Exception:
            temporary.unlink(missing_ok=True)
            raise
