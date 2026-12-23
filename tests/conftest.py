from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def multilang():
    path = Path(__file__).parent / "fixtures/multilang.mkv"
    if not path.exists():
        pytest.fail(f"missing test fixture: {path} (see tests/fixtures/README.md)")
    return path
