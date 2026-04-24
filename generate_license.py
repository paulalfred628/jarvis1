#!/usr/bin/env python3
"""
JARVIS License Key Generator — run this to mint new license keys for customers.

Usage:
    python generate_license.py pro
    python generate_license.py enterprise --serial CUST001
    python generate_license.py pro --count 10

Set LICENSE_SECRET in .env to your own secret before distributing any keys.
"""

import argparse
import random
import string
import sys
from pathlib import Path

# Load .env so LICENSE_SECRET is picked up
_env = Path(__file__).parent / ".env"
if _env.exists():
    for line in _env.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, _, v = line.partition("=")
            import os; os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))

from monetization import generate_license_key, validate_license_key, TIERS


def random_serial(length: int = 8) -> str:
    chars = string.ascii_uppercase + string.digits
    return "".join(random.choices(chars, k=length))


def main():
    parser = argparse.ArgumentParser(description="Mint JARVIS license keys")
    parser.add_argument("tier", choices=list(TIERS.keys()), help="Subscription tier")
    parser.add_argument("--serial", default=None, help="Custom serial (e.g. CUST001)")
    parser.add_argument("--count", type=int, default=1, help="How many keys to generate")
    args = parser.parse_args()

    for _ in range(args.count):
        serial = args.serial or random_serial()
        key = generate_license_key(args.tier, serial)
        valid, tier, err = validate_license_key(key)
        status = "✓ valid" if valid else f"✗ {err}"
        print(f"{key}  [{status}]")


if __name__ == "__main__":
    main()
