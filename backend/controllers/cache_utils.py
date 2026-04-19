import json
from flask import current_app


def _cache_backend():
    cache_ext = current_app.extensions.get("cache", {})
    if not cache_ext:
        return None
    try:
        return next(iter(cache_ext.values()))
    except Exception:
        return None


def cache_get_json(key):
    backend = _cache_backend()
    if backend is None:
        return None
    raw = backend.get(key)
    if raw is None:
        return None
    if isinstance(raw, (dict, list)):
        return raw
    try:
        return json.loads(raw)
    except Exception:
        return None


def cache_set_json(key, value, timeout=120):
    backend = _cache_backend()
    if backend is None:
        return
    try:
        backend.set(key, json.dumps(value), timeout=timeout)
    except Exception:
        pass


def clear_all_cache():
    backend = _cache_backend()
    if backend is None:
        return
    try:
        backend.clear()
    except Exception:
        pass
