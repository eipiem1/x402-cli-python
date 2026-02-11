"""
Pytest configuration and fixtures
"""
import os
import tempfile
from pathlib import Path
from click.testing import CliRunner
import pytest


@pytest.fixture
def cli_runner():
    """CLI test runner fixture"""
    return CliRunner()


@pytest.fixture
def temp_cwd():
    """Temporary working directory fixture"""
    with tempfile.TemporaryDirectory() as tmpdir:
        original_cwd = Path.cwd()
        try:
            os.chdir(tmpdir)
            yield Path(tmpdir)
        finally:
            os.chdir(original_cwd)


@pytest.fixture
def temp_dir():
    """Temporary directory fixture for file operations"""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)
