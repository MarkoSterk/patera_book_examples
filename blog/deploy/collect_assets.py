"""Collect optional packaged Admin assets without importing the app."""
from importlib.util import find_spec
from pathlib import Path
from shutil import copytree

destination = Path("/opt/assets/admin")
destination.mkdir(parents=True, exist_ok=True)
spec = find_spec("patera.admin")
if spec is not None and spec.origin is not None:
    source = Path(spec.origin).parent / "static"
    copytree(source, destination, dirs_exist_ok=True)
