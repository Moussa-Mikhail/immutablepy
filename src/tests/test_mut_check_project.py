"""`immut check` checks the caller's project: its own modules, Python version and `ty` settings."""

import subprocess
import sys
from pathlib import Path

import pytest

_CONSUMER = """from pkg.a import x

y: str = x
"""

_PYPROJECT = """[project]
name = "consumer"
version = "0"
"""


def _write_project(root: Path, *, source_dir: str = ".", pyproject: str = _PYPROJECT) -> Path:
    """Lay out a package whose one module has a type error only visible if its import resolves."""
    package = root / source_dir / "pkg"
    package.mkdir(parents=True)
    (root / "pyproject.toml").write_text(pyproject)
    (package / "__init__.py").write_text("")
    (package / "a.py").write_text("x: int = 1\n")
    (package / "b.py").write_text(_CONSUMER)
    return package / "b.py"


def _check(path: Path, *flags: str, cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "mut_check.cli", "check", *flags, str(path)],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize("source_dir", [".", "src"], ids=["flat", "src-layout"])
@pytest.mark.parametrize("run_from", [".", "elsewhere"], ids=["from-root", "from-subdirectory"])
def test_first_party_imports_resolve(tmp_path: Path, source_dir: str, run_from: str) -> None:
    module = _write_project(tmp_path, source_dir=source_dir)
    cwd = tmp_path / run_from
    cwd.mkdir(exist_ok=True)

    result = _check(module, cwd=cwd)

    assert "invalid-assignment" in result.stdout
    assert "unresolved-import" not in result.stdout


def test_python_version_comes_from_requires_python(tmp_path: Path) -> None:
    module = _write_project(tmp_path, pyproject=_PYPROJECT + 'requires-python = ">=3.11"\n')
    module.write_text("type Alias = int\n")

    result = _check(module, cwd=tmp_path)

    assert "Python 3.11" in result.stdout


def test_project_rule_levels_apply(tmp_path: Path) -> None:
    module = _write_project(tmp_path, pyproject=_PYPROJECT + '[tool.ty.rules]\ninvalid-assignment = "ignore"\n')

    result = _check(module, cwd=tmp_path)

    assert result.returncode == 0


@pytest.mark.parametrize(("flags", "exit_code"), [((), 1), (("--untyped=permissive",), 0)], ids=["config", "flag"])
def test_untyped_flag_overrides_the_project_rule_level(tmp_path: Path, flags: tuple[str, ...], exit_code: int) -> None:
    pyproject = _PYPROJECT + '[tool.ty.rules]\nreassignment-in-untyped-scope = "error"\n'
    module = _write_project(tmp_path, pyproject=pyproject)
    module.write_text("total = 0\ntotal = 1\n")

    result = _check(module, *flags, cwd=tmp_path)

    assert result.returncode == exit_code
