import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from vercel_adapter import make_handler  # noqa: E402

handler = make_handler("/dashboard")
