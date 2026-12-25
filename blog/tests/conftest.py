"""Settings for plain `pytest`; `patera test` loads the same file itself."""
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env.test", override=False)
