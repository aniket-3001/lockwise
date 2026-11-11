import subprocess
import sys
from pathlib import Path

import pytest

from lockwise.errors import BY_CODE, REGISTRY, LockwiseError

ROOT = Path(__file__).resolve().parent.parent


def test_codes_unique() -> None:
    codes = [e.code for e in REGISTRY]
    assert len(codes) == len(set(codes))
    assert all(c.startswith("LW-") for c in codes)


def test_unregistered_code_rejected() -> None:
    with pytest.raises(KeyError):
        LockwiseError("LW-Z999")


def test_message_has_code_and_location() -> None:
    err = LockwiseError("LW-I001", "unexpected token", location="a.sql:3:7")
    assert "LW-I001" in str(err)
    assert "a.sql:3:7" in str(err)
    assert BY_CODE["LW-I001"].exit_code == "3"


def test_generated_doc_is_current() -> None:
    r = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "gen_docs.py"), "--check"],
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0, r.stdout
