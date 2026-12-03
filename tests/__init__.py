"""Keep tests away from the user's real data: finished AI passages and library usage state."""
import os
import tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp(prefix="actgen-test-")
os.environ["ACTGEN_AI_POOL"] = os.path.join(_tmp, "ai_pool")
os.environ.setdefault("ACTGEN_STATE", os.path.join(_tmp, "used.json"))

from actgen import ai_pool  # noqa: E402

ai_pool.POOL = Path(os.environ["ACTGEN_AI_POOL"])
