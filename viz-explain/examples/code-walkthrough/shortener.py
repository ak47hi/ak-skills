"""A tiny link shortener: the code the worked example walks through."""
import hashlib
from urllib.parse import urlsplit, urlunsplit

ALPHABET = "abcdefghijkmnpqrstuvwxyz23456789"  # no l, o, 0 or 1: they are easy to misread
STORE = {}


def normalize(url):
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https"):
        raise ValueError(f"unsupported scheme: {parts.scheme!r}")
    host = parts.hostname.lower()
    path = parts.path or "/"
    return urlunsplit((parts.scheme, host, path, parts.query, ""))


def make_code(url, length=6):
    digest = hashlib.sha256(url.encode("utf-8")).digest()
    number = int.from_bytes(digest[:8], "big")
    chars = []
    for _ in range(length):
        number, rest = divmod(number, len(ALPHABET))
        chars.append(ALPHABET[rest])
    return "".join(chars)


def save(code, url):
    existing = STORE.get(code)
    if existing is not None and existing != url:
        raise KeyError(f"code {code} already points at {existing}")
    STORE[code] = url
    return {"code": code, "url": url, "new": existing is None}


def shorten(url, base="https://sho.rt/"):
    clean = normalize(url)
    code = make_code(clean)
    record = save(code, clean)
    return {"short": base + code, "target": record["url"], "created": record["new"]}
