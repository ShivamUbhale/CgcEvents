import os
import sys
from pathlib import Path
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'CGCEventHub.settings')

# Python 3.8 pysqlite3 fallback (same logic as manage.py).
if sys.version_info < (3, 9):
    try:
        import pysqlite3
        sys.modules['sqlite3'] = pysqlite3
    except ImportError:
        pass

# Ensure required directories exist when deployed on a fresh server.
_base = Path(__file__).resolve().parent.parent
(_base / 'media').mkdir(exist_ok=True)
(_base / 'static').mkdir(exist_ok=True)

application = get_wsgi_application()
