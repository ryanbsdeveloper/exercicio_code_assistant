import os
import fnmatch
import time
from pathlib import Path

from agno.tools import Toolkit
from log import log_event


IGNORE_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build"}
IGNORE_FILES = {".env", ".gitignore"}
IGNORE_GLOBS = {"*.bak", "*.log"}

ALLOWED_EXTS = {
    ".py", ".js", ".ts", ".tsx", ".jsx",
    ".json", ".yml", ".yaml", ".toml",
    ".md", ".txt", ".html", ".css",
}

class Workspace(Toolkit):
    def __init__(self, root, log_path, dry_run=False, **kwargs):
        self.root = Path(root).resolve()
        self.log_path = str(log_path)
        self.dry_run = dry_run

        super().__init__(
            name="workspace",
            instructions="Ferramentas para listar, ler e escrever arquivos do projeto.",
            tools=[self.list_files, self.read_code, self.write_file],
            **kwargs,
        )

    def _safe_path(self, rel):
        p = (self.root / rel).resolve()
        if p != self.root and self.root not in p.parents:
            raise ValueError("path fora do projeto")
        return p

    def _is_allowed(self, p: Path):
        if not p.is_file():
            return False
        if p.name in IGNORE_FILES:
            return False
        if any(fnmatch.fnmatch(p.name, g) for g in IGNORE_GLOBS):
            return False
        return p.suffix.lower() in ALLOWED_EXTS


    def list_files(self, run_context=None):
        log_event(self.log_path, "list_files", {"root": str(self.root)})

        files = []

        for dirpath, dirnames, filenames in os.walk(self.root):
            dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]

            for name in filenames:
                p = Path(dirpath) / name
                if self._is_allowed(p):
                    files.append(str(p.relative_to(self.root)))

        return sorted(files)

    def read_code(self, paths=None, run_context=None):
        if not paths:
            return {}

        if isinstance(paths, str):
            paths = [paths]

        log_event(self.log_path, "read_code", {"paths": paths})

        result = {}

        for rel in paths:
            try:
                p = self._safe_path(rel)
            except ValueError:
                result[rel] = "ERROR: path fora do projeto"
                continue

            if not p.exists():
                result[rel] = "ERROR: arquivo não existe"
            elif not self._is_allowed(p):
                result[rel] = "ERROR: arquivo bloqueado"
            else:
                result[rel] = p.read_text(encoding="utf-8", errors="replace")

        return result

    def write_file(self, filepath, content, run_context=None):
        log_event(
            self.log_path,
            "write_file",
            {"filepath": filepath, "dry_run": self.dry_run},
        )

        try:
            p = self._safe_path(filepath)
        except ValueError:
            return {"status": "error", "message": "path fora do projeto"}

        if p.suffix.lower() not in ALLOWED_EXTS:
            return {"status": "error", "message": "extensão não permitida"}

        p.parent.mkdir(parents=True, exist_ok=True)

        if p.exists() and not self.dry_run:
            ts = time.strftime("%Y%m%d-%H%M%S")
            backup = p.with_suffix(p.suffix + f".{ts}.bak")
            backup.write_text(
                p.read_text(encoding="utf-8", errors="replace"),
                encoding="utf-8",
            )

        if self.dry_run:
            return {"status": "ok", "message": f"[dry-run] escreveria: {filepath}"}

        p.write_text(content, encoding="utf-8")
        return {"status": "ok", "message": f"salvo: {filepath}"}
