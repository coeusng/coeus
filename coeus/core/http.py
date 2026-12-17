"""Outbound HTTPS helper with a reliable CA bundle.

Some Python installs (python.org builds on macOS, some shared hosts) ship
without system CA certificates, which makes every HTTPS call fail. certifi
provides Mozilla's CA bundle so verification works everywhere.
"""
import ssl
import urllib.request

try:
    import certifi

    _SSL_CONTEXT = ssl.create_default_context(cafile=certifi.where())
except ImportError:  # fall back to the system store
    _SSL_CONTEXT = ssl.create_default_context()


def urlopen(request, timeout=20):
    return urllib.request.urlopen(request, timeout=timeout, context=_SSL_CONTEXT)
