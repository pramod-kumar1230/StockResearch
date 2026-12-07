import json
from pathlib import Path

from stockresearch.manifest import new_manifest, save_manifest


def test_manifest_saved_atomically(tmp_path: Path) -> None:
    manifest = new_manifest(tmp_path, "db init", "TEST")
    manifest["status"] = "success"
    path = save_manifest(manifest, tmp_path)
    assert json.loads(path.read_text())["run_id"] == manifest["run_id"]
    assert not path.with_suffix(".tmp").exists()
