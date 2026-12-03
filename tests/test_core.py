import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import slugknife

ROOT = Path(__file__).resolve().parent.parent
VECTORS = json.loads((ROOT / "tests" / "vectors.json").read_text(encoding="utf-8"))


@pytest.mark.parametrize("vector", VECTORS, ids=[repr(v["input"]) + str(v.get("language")) for v in VECTORS])
def test_python_matches_vectors(vector):
    result = slugknife.slugify(
        vector["input"],
        language=vector.get("language"),
        max_length=vector.get("max_length"),
        allow_unicode=vector.get("allow_unicode", False),
    )
    assert result == vector["expected"]


def test_javascript_matches_vectors_and_django():
    node = shutil.which("node")
    if node is None:
        pytest.fail("node is required: the JavaScript build must give the same results as Python")
    run = subprocess.run([node, str(ROOT / "tests" / "run_vectors.js")], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout + run.stderr


def test_generated_javascript_is_current():
    run = subprocess.run([sys.executable, str(ROOT / "tools" / "build_js.py"), "--check"], capture_output=True, text=True)
    assert run.returncode == 0, run.stdout


def test_languages_lists_tables_without_base():
    assert slugknife.languages() == ["de"]


def test_language_is_converted_to_text():
    assert slugknife.slugify("Grüße", language=5) == "grusse"


def test_version_matches_pyproject():
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'version = {attr = "slugknife.__version__"}' in text
