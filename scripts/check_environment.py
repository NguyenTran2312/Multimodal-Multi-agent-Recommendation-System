"""Read-only preflight for an independently installed project virtualenv."""
from __future__ import annotations

import importlib.metadata
import importlib.util
import json
from pathlib import Path
import sys


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    prefix = Path(sys.prefix).resolve()
    problems = []
    if sys.prefix == sys.base_prefix:
        problems.append("Run this command with the project virtualenv's Python.")
    for entry in sys.path:
        path = Path(entry).resolve()
        if 'site-packages' in path.parts and not path.is_relative_to(prefix):
            problems.append(f"External site-packages on sys.path: {path}")
    versions = {}
    for line in (root / 'requirements.txt').read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        name, expected = line.split('==')
        try:
            package = importlib.metadata.distribution(name)
        except importlib.metadata.PackageNotFoundError:
            problems.append(f"Missing dependency: {name}")
            continue
        versions[name] = package.version
        if package.version != expected:
            problems.append(f"Version mismatch: {name} {package.version}, expected {expected}")
        if not Path(package.locate_file('')).resolve().is_relative_to(prefix):
            problems.append(f"Dependency outside virtualenv: {name}")
    for name in ['torch', 'transformers', 'sentence_transformers', 'chromadb', 'gradio']:
        spec = importlib.util.find_spec(name)
        if spec is None or not spec.origin or not Path(spec.origin).resolve().is_relative_to(prefix):
            problems.append(f"Import is missing or resolves outside virtualenv: {name}")
    print(json.dumps(dict(python=sys.version, executable=sys.executable,
                         prefix=str(prefix), versions=versions, problems=problems), indent=2))
    return int(bool(problems))


if __name__ == '__main__':
    raise SystemExit(main())
