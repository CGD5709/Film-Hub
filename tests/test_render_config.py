"""Unit checks for Render deployment entrypoint, production features, and Alembic history."""

import re
from pathlib import Path

import pytest

from app.feature_loader import declared_features

pytestmark = pytest.mark.unit

ROOT = Path(__file__).resolve().parent.parent


def test_prod_features_include_fakenodo_and_filmdataset():
    features = declared_features("prod")
    assert {"auth", "dataset", "fakenodo", "filmdataset", "public"}.issubset(features)


def test_render_entrypoint_uses_dynamic_port_and_lf_endings():
    entrypoint = ROOT / "docker" / "entrypoints" / "render_entrypoint.sh"
    raw = entrypoint.read_bytes()
    assert b"\r\n" not in raw

    text = raw.decode("utf-8")
    assert "0.0.0.0:${PORT:-80}" in text
    assert "0.0.0.0:80" not in text


def test_alembic_migrations_form_single_linear_chain():
    versions_dir = ROOT / "migrations" / "versions"
    migration_files = sorted(p for p in versions_dir.glob("*.py") if p.name != "__init__.py")
    assert len(migration_files) >= 3

    revisions: dict[str, str | None] = {}
    rev_re = re.compile(r"^revision\s*=\s*['\"]([^'\"]+)['\"]", re.MULTILINE)
    down_re = re.compile(r"^down_revision\s*=\s*(None|['\"][^'\"]+['\"])", re.MULTILINE)

    for path in migration_files:
        content = path.read_text(encoding="utf-8")
        rev_match = rev_re.search(content)
        down_match = down_re.search(content)
        assert rev_match is not None, f"Missing revision in {path.name}"
        assert down_match is not None, f"Missing down_revision in {path.name}"

        rev = rev_match.group(1)
        raw_down = down_match.group(1)
        down = None if raw_down == "None" else raw_down.strip("'\"")
        assert rev not in revisions, f"Duplicate revision {rev}"
        revisions[rev] = down

    roots = [rev for rev, down in revisions.items() if down is None]
    assert len(roots) == 1

    non_null_downs = [down for down in revisions.values() if down is not None]
    assert len(non_null_downs) == len(set(non_null_downs))
    assert set(non_null_downs).issubset(revisions.keys())

    heads = set(revisions.keys()) - set(non_null_downs)
    assert len(heads) == 1
