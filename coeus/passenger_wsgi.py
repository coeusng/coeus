"""Entry point for cPanel "Setup Python App" (Phusion Passenger)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "coeus.settings")

from coeus.wsgi import application  # noqa: E402,F401
