"""Тесты работают на временной базе — рабочую не трогаем."""
import os
import sys
import tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp(prefix="fam_test_")
os.environ["DB_PATH"] = str(Path(_tmp) / "test.db")
os.environ["PAYMENTS_DEMO"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import migrate  # noqa: E402

migrate.run()
