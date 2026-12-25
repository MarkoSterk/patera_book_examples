"""Fail unless the private readiness endpoint returns HTTP 200."""
from urllib.request import urlopen

with urlopen("http://127.0.0.1:8000/health", timeout=3) as response:
    if response.status != 200:
        raise SystemExit(1)
