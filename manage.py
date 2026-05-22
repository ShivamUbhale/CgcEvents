#!/usr/bin/env python
"""Django's command-line utility for administrative tasks."""
import os
import sys
from pathlib import Path


def _check_python_version():
    """
    Django 4.2 supports Python 3.8+, but some Python 3.8 distributions
    (notably Anaconda) ship SQLite compiled with SQLITE_OMIT_FOREIGN_KEY,
    which prevents migrations from running.

    Recommended: Python 3.9+ from python.org (ships with a full SQLite build).

    If you must use Python 3.8 Anaconda, install pysqlite3-binary (Linux/Mac)
    or upgrade to Python 3.9+ from python.org.
    """
    if sys.version_info < (3, 9):
        # Try to replace the broken SQLite with pysqlite3 which bundles its own.
        try:
            import pysqlite3  # noqa: F401
            sys.modules['sqlite3'] = pysqlite3
        except ImportError:
            # Check whether the system SQLite supports foreign keys.
            import sqlite3
            conn = sqlite3.connect(':memory:')
            result = conn.execute('PRAGMA foreign_keys').fetchone()
            conn.close()
            if result is None:
                print(
                    "\n"
                    "  WARNING: Your Python 3.8 SQLite build does not support "
                    "foreign key constraints (SQLITE_OMIT_FOREIGN_KEY).\n"
                    "  Migrations WILL fail.  Fix options:\n"
                    "    1. Upgrade to Python 3.9+ from https://python.org  (recommended)\n"
                    "    2. pip install pysqlite3-binary  (Linux/Mac only)\n",
                    file=sys.stderr,
                )


def main():
    """Run administrative tasks."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'CGCEventHub.settings')

    _check_python_version()

    # Ensure required directories exist on a fresh checkout.
    _base = Path(__file__).resolve().parent
    (_base / 'media').mkdir(exist_ok=True)
    (_base / 'static').mkdir(exist_ok=True)

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
