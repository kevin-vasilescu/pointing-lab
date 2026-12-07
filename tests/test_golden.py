"""Golden-file tests against the Example 9 fixture."""

import json
from pathlib import Path

from pointing_lab.analysis import analyze_paths
from pointing_lab.config import Config

GOLDEN_DIR = Path(__file__).parent / "fixtures" / "golden"


def test_golden_json(small_fixture: Path) -> None:
    result = analyze_paths([str(small_fixture)], Config())
    got = json.loads(result.to_json())
    golden_path = GOLDEN_DIR / "small.json"
    if not golden_path.exists():
        GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
        golden_path.write_text(result.to_json(), encoding="utf-8")
    expected = json.loads(golden_path.read_text(encoding="utf-8"))
    assert got["devices"] == expected["devices"]
    assert got["regression"] == expected["regression"]


def test_golden_markdown(small_fixture: Path) -> None:
    result = analyze_paths([str(small_fixture)], Config())
    golden_path = GOLDEN_DIR / "small.md"
    if not golden_path.exists():
        GOLDEN_DIR.mkdir(parents=True, exist_ok=True)
        golden_path.write_text(result.to_markdown(), encoding="utf-8")
    expected = golden_path.read_text(encoding="utf-8")
    assert result.to_markdown() == expected
