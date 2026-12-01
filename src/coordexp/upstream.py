"""Puts the pinned mhri_intent checkout on sys.path and checks that it is the pinned commit."""
import hashlib
import json
import os
import sys

PKG_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_CHECKOUT = os.path.join(PKG_ROOT, "private", "src-clone", "mhri_intent")
PINNED_COMMIT = "9e7c90b2a858252f2783096a54b04eb7f837923b"
HASH_FILE = os.path.join(PKG_ROOT, "environment", "upstream-inputs.json")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def verify(checkout=DEFAULT_CHECKOUT):
    """Return a list of files whose bytes differ from the recorded pin."""
    with open(HASH_FILE) as f:
        pinned = json.load(f)["files"]
    return [rel for rel, digest in pinned.items()
            if not os.path.exists(os.path.join(checkout, rel)) or sha256(os.path.join(checkout, rel)) != digest]


def activate(checkout=None):
    checkout = checkout or os.environ.get("MHRI_CHECKOUT") or DEFAULT_CHECKOUT
    bad = verify(checkout)
    if bad:
        raise SystemExit(f"mhri_intent checkout at {checkout} differs from the pin: {bad}")
    src = os.path.join(checkout, "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    return checkout
