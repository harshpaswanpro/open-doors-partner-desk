from pathlib import Path

import pytest

from opendoors import report

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def root():
    return ROOT


@pytest.fixture(scope="session")
def data():
    return report.read(ROOT)


@pytest.fixture(scope="session")
def out():
    return report.summary(ROOT)