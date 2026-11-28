"""Tests for tools/changelog_fragments.py (changelog.d/ → CHANGELOG.md)."""
import importlib.util
from pathlib import Path

_TOOL_PATH = Path(__file__).resolve().parents[1] / "tools" / "changelog_fragments.py"
_spec = importlib.util.spec_from_file_location("changelog_fragments", _TOOL_PATH)
tool = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tool)

CHANGELOG = "# Changelog\n\n## Unreleased\n\n- Older entry.\n- Oldest entry.\n"


def _setup(tmp_path, fragments, changelog=CHANGELOG):
    log = tmp_path / "CHANGELOG.md"
    log.write_text(changelog, encoding="utf-8")
    frag_dir = tmp_path / "changelog.d"
    frag_dir.mkdir()
    (frag_dir / "README.md").write_text("How fragments work.\n", encoding="utf-8")
    for name, text in fragments.items():
        (frag_dir / name).write_text(text, encoding="utf-8")
    return log, frag_dir


def test_fragments_go_to_top_of_unreleased_and_are_deleted(tmp_path):
    log, frag_dir = _setup(tmp_path, {"a-fix.md": "- Fixed A.\n", "b-feature.md": "- Added B.\n"})

    used = tool.assemble(log, frag_dir)

    assert [p.name for p in used] == ["a-fix.md", "b-feature.md"]
    assert log.read_text(encoding="utf-8") == (
        "# Changelog\n\n## Unreleased\n\n- Added B.\n- Fixed A.\n- Older entry.\n- Oldest entry.\n")
    assert sorted(p.name for p in frag_dir.iterdir()) == ["README.md"]


def test_no_fragments_leaves_changelog_untouched(tmp_path):
    log, frag_dir = _setup(tmp_path, {})
    assert tool.assemble(log, frag_dir) == []
    assert log.read_text(encoding="utf-8") == CHANGELOG


def test_free_text_and_multiline_fragments_become_bullets(tmp_path):
    log, frag_dir = _setup(tmp_path, {"x.md": "Fixed a thing\nacross two lines.\n",
                                       "y.md": "- First bullet.\n- Second bullet.\n"})
    tool.assemble(log, frag_dir)
    text = log.read_text(encoding="utf-8")
    assert "- First bullet.\n- Second bullet.\n- Fixed a thing\n  across two lines.\n- Older entry." in text


def test_missing_unreleased_section_is_created(tmp_path):
    log, frag_dir = _setup(tmp_path, {"a.md": "- New.\n"},
                           changelog="# Changelog\n\n## 0.5.0\n\n- Released.\n")
    tool.assemble(log, frag_dir)
    assert log.read_text(encoding="utf-8") == (
        "# Changelog\n\n## Unreleased\n\n- New.\n\n## 0.5.0\n\n- Released.\n")


def test_symlinked_fragment_is_refused_and_nothing_changes(tmp_path):
    import pytest

    secret = tmp_path / "secret.txt"
    secret.write_text("token=abc\n", encoding="utf-8")
    log, frag_dir = _setup(tmp_path, {"ok.md": "- Fine.\n"})
    (frag_dir / "evil.md").symlink_to(secret)

    with pytest.raises(tool.UnsafeFragmentError):
        tool.assemble(log, frag_dir)
    assert log.read_text(encoding="utf-8") == CHANGELOG
    assert (frag_dir / "ok.md").exists()


def test_symlinked_fragment_directory_is_refused(tmp_path):
    import pytest

    real = tmp_path / "elsewhere"
    real.mkdir()
    (real / "a.md").write_text("- From elsewhere.\n", encoding="utf-8")
    log = tmp_path / "CHANGELOG.md"
    log.write_text(CHANGELOG, encoding="utf-8")
    (tmp_path / "changelog.d").symlink_to(real, target_is_directory=True)

    with pytest.raises(tool.UnsafeFragmentError):
        tool.assemble(log, tmp_path / "changelog.d")
    assert log.read_text(encoding="utf-8") == CHANGELOG


def test_dry_run_changes_nothing(tmp_path, capsys):
    log, frag_dir = _setup(tmp_path, {"a.md": "- New.\n"})
    tool.assemble(log, frag_dir, dry_run=True)
    assert "- New.\n- Older entry." in capsys.readouterr().out
    assert log.read_text(encoding="utf-8") == CHANGELOG
    assert (frag_dir / "a.md").exists()
