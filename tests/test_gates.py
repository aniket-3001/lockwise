import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import check_deps  # noqa: E402
import claims  # noqa: E402


def test_dependency_direction_clean() -> None:
    assert check_deps.violations() == []


def test_dependency_gate_detects_seeded_defect(tmp_path: Path) -> None:
    (tmp_path / "parser").mkdir()
    (tmp_path / "cli").mkdir()
    (tmp_path / "parser" / "bad.py").write_text("from lockwise.cli import main\n")
    assert len(check_deps.violations(tmp_path)) == 1


def test_claims_registry_resolves() -> None:
    assert claims.check() == []


def test_claims_gate_detects_missing_test(tmp_path: Path) -> None:
    f = tmp_path / "c.toml"
    f.write_text('[[claim]]\nid="X"\ntext="t"\n')
    assert claims.check(f) == ["X: no supporting test or evidence"]


def test_parser_binding_parses_and_reports_position() -> None:
    import pgparse

    ast = pgparse.parse("ALTER TABLE t ALTER COLUMN a TYPE bigint")
    assert "AlterTableStmt" in ast[0]["stmt"]
    try:
        pgparse.parse("SELEC 1")
    except pgparse.PGQueryError as e:
        assert "position 1" in str(e)
    else:
        raise AssertionError("expected syntax error")
