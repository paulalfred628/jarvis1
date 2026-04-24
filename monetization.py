"""
JARVIS Monetization — Subscription tiers, quota enforcement, Stripe integration.

Tiers:
  free:       500 voice interactions/month, 1 concurrent build, basic features
  pro:        Unlimited interactions, 5 concurrent builds, all features ($29/mo)
  enterprise: Unlimited everything, team features ($99/mo)

Activation paths:
  1. License key  — JARVIS-PRO-XXXX-XXXX (offline, HMAC-signed)
  2. Stripe       — checkout session → webhook → tier upgrade
"""

import hashlib
import hmac
import json
import os
import sqlite3
import time
from pathlib import Path
from typing import Optional

# ---------------------------------------------------------------------------
# Tier definitions
# ---------------------------------------------------------------------------

TIERS: dict[str, dict] = {
    "free": {
        "name": "Free",
        "price_monthly": 0,
        "monthly_api_calls": 500,
        "concurrent_builds": 1,
        "features": ["voice", "calendar", "mail", "notes", "memory"],
        "badge_color": "#555",
        "description": "500 voice interactions/month",
    },
    "pro": {
        "name": "Pro",
        "price_monthly": 29,
        "monthly_api_calls": None,  # unlimited
        "concurrent_builds": 5,
        "features": ["voice", "calendar", "mail", "notes", "memory", "planning", "qa", "research", "suggestions"],
        "badge_color": "#3b82f6",
        "description": "Unlimited interactions · all features",
    },
    "enterprise": {
        "name": "Enterprise",
        "price_monthly": 99,
        "monthly_api_calls": None,  # unlimited
        "concurrent_builds": 20,
        "features": ["all"],
        "badge_color": "#8b5cf6",
        "description": "Unlimited everything · team features",
    },
}

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

DB_PATH = Path(__file__).parent / "data" / "subscription.db"


class SubscriptionDB:
    def __init__(self):
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        self._init_schema()

    def _init_schema(self):
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS subscription (
                id INTEGER PRIMARY KEY,
                tier TEXT DEFAULT 'free',
                stripe_customer_id TEXT,
                stripe_subscription_id TEXT,
                license_key TEXT,
                activated_at REAL,
                expires_at REAL,
                email TEXT
            );
            CREATE TABLE IF NOT EXISTS monthly_usage (
                month TEXT PRIMARY KEY,
                api_calls INTEGER DEFAULT 0
            );
        """)
        self.conn.commit()
        row = self.conn.execute("SELECT id FROM subscription LIMIT 1").fetchone()
        if not row:
            self.conn.execute("INSERT INTO subscription (tier) VALUES ('free')")
            self.conn.commit()

    def get_subscription(self) -> dict:
        row = self.conn.execute(
            "SELECT tier, stripe_customer_id, stripe_subscription_id, license_key, activated_at, expires_at, email "
            "FROM subscription LIMIT 1"
        ).fetchone()
        if not row:
            return {"tier": "free"}
        keys = ["tier", "stripe_customer_id", "stripe_subscription_id", "license_key", "activated_at", "expires_at", "email"]
        sub = dict(zip(keys, row))
        if sub.get("expires_at") and sub["expires_at"] < time.time():
            sub["tier"] = "free"
        return sub

    def set_tier(
        self,
        tier: str,
        stripe_customer_id: str = None,
        stripe_subscription_id: str = None,
        expires_at: float = None,
        email: str = None,
    ):
        self.conn.execute(
            """UPDATE subscription SET
                tier=?,
                stripe_customer_id=COALESCE(?, stripe_customer_id),
                stripe_subscription_id=COALESCE(?, stripe_subscription_id),
                expires_at=COALESCE(?, expires_at),
                email=COALESCE(?, email),
                activated_at=?
               WHERE id=(SELECT id FROM subscription LIMIT 1)""",
            (tier, stripe_customer_id, stripe_subscription_id, expires_at, email, time.time()),
        )
        self.conn.commit()

    def set_license(self, key: str, tier: str, expires_at: float = None):
        self.conn.execute(
            """UPDATE subscription SET license_key=?, tier=?, expires_at=?, activated_at=?
               WHERE id=(SELECT id FROM subscription LIMIT 1)""",
            (key, tier, expires_at, time.time()),
        )
        self.conn.commit()

    def get_monthly_calls(self) -> int:
        month = time.strftime("%Y-%m")
        row = self.conn.execute("SELECT api_calls FROM monthly_usage WHERE month=?", (month,)).fetchone()
        return row[0] if row else 0

    def increment_calls(self) -> int:
        month = time.strftime("%Y-%m")
        self.conn.execute(
            "INSERT INTO monthly_usage (month, api_calls) VALUES (?, 1) "
            "ON CONFLICT(month) DO UPDATE SET api_calls=api_calls+1",
            (month,),
        )
        self.conn.commit()
        return self.get_monthly_calls()


_db: Optional[SubscriptionDB] = None


def get_db() -> SubscriptionDB:
    global _db
    if _db is None:
        _db = SubscriptionDB()
    return _db


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_subscription_status() -> dict:
    """Return current plan details + usage for the API/frontend."""
    db = get_db()
    sub = db.get_subscription()
    tier_key = sub.get("tier", "free")
    tier = TIERS.get(tier_key, TIERS["free"])
    monthly_calls = db.get_monthly_calls()
    limit = tier["monthly_api_calls"]
    at_limit = limit is not None and monthly_calls >= limit
    percent_used = min(100, int(monthly_calls / limit * 100)) if limit else 0

    return {
        "tier": tier_key,
        "tier_name": tier["name"],
        "badge_color": tier["badge_color"],
        "price_monthly": tier["price_monthly"],
        "description": tier["description"],
        "monthly_calls": monthly_calls,
        "monthly_limit": limit,
        "concurrent_builds": tier["concurrent_builds"],
        "features": tier["features"],
        "email": sub.get("email"),
        "expires_at": sub.get("expires_at"),
        "stripe_subscription_id": sub.get("stripe_subscription_id"),
        "at_limit": at_limit,
        "percent_used": percent_used,
    }


def check_quota() -> tuple[bool, str]:
    """Return (allowed, message). Call before every LLM interaction."""
    db = get_db()
    sub = db.get_subscription()
    tier = TIERS.get(sub.get("tier", "free"), TIERS["free"])
    limit = tier["monthly_api_calls"]
    if limit is None:
        return True, ""
    calls = db.get_monthly_calls()
    if calls >= limit:
        return False, (
            f"Monthly limit reached ({calls}/{limit} interactions). "
            "Upgrade to Pro for unlimited access — say 'upgrade JARVIS' or visit Settings."
        )
    return True, ""


def record_api_call():
    """Increment the monthly call counter. Call after every successful LLM response."""
    get_db().increment_calls()


# ---------------------------------------------------------------------------
# License key validation
# ---------------------------------------------------------------------------

def _license_secret() -> str:
    return os.getenv("LICENSE_SECRET", "jarvis-license-v1-2025")


def generate_license_key(tier: str, serial: str) -> str:
    """
    Generate a signed license key.  For internal/admin use only.
    Format: JARVIS-{TIER}-{SERIAL}-{HMAC8}
    """
    tier = tier.upper()
    payload = f"{tier}:{serial}"
    sig = hmac.new(_license_secret().encode(), payload.encode(), hashlib.sha256).hexdigest()[:8].upper()
    return f"JARVIS-{tier}-{serial}-{sig}"


def validate_license_key(key: str) -> tuple[bool, str, str]:
    """
    Validate a JARVIS license key.
    Returns (valid, tier_key, error_message).
    """
    try:
        parts = key.strip().upper().split("-")
        if len(parts) < 4 or parts[0] != "JARVIS":
            return False, "", "Invalid key format (expected JARVIS-TIER-SERIAL-SIG)"
        tier = parts[1].lower()
        if tier not in TIERS:
            return False, "", f"Unknown tier '{tier}'"
        serial = "-".join(parts[2:-1])
        sig_provided = parts[-1]
        payload = f"{tier.upper()}:{serial}"
        sig_expected = hmac.new(_license_secret().encode(), payload.encode(), hashlib.sha256).hexdigest()[:8].upper()
        if not hmac.compare_digest(sig_expected, sig_provided):
            return False, "", "License key signature invalid"
        return True, tier, ""
    except Exception as e:
        return False, "", str(e)


# ---------------------------------------------------------------------------
# Stripe integration
# ---------------------------------------------------------------------------

async def create_stripe_checkout(tier: str, success_url: str, cancel_url: str) -> dict:
    """Create a Stripe Checkout session. Returns {checkout_url} or {error}."""
    try:
        import stripe  # type: ignore
    except ImportError:
        return {"error": "stripe package not installed. Run: pip install stripe"}

    stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "")
    if not stripe.api_key:
        return {"error": "STRIPE_SECRET_KEY not set in .env"}

    price_ids = {
        "pro": os.getenv("STRIPE_PRO_PRICE_ID", ""),
        "enterprise": os.getenv("STRIPE_ENTERPRISE_PRICE_ID", ""),
    }
    price_id = price_ids.get(tier, "")
    if not price_id:
        return {"error": f"STRIPE_{tier.upper()}_PRICE_ID not set in .env"}

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[{"price": price_id, "quantity": 1}],
            mode="subscription",
            success_url=success_url + "?session_id={CHECKOUT_SESSION_ID}",
            cancel_url=cancel_url,
            metadata={"tier": tier},
        )
        return {"checkout_url": session.url, "session_id": session.id}
    except Exception as e:
        return {"error": str(e)}


async def handle_stripe_webhook(payload: bytes, sig_header: str) -> dict:
    """Process Stripe webhook events to update subscription state."""
    try:
        import stripe  # type: ignore
    except ImportError:
        return {"error": "stripe package not installed"}

    stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "")
    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET", "")

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except stripe.error.SignatureVerificationError:
        return {"error": "Invalid Stripe signature"}
    except Exception as e:
        return {"error": str(e)}

    db = get_db()
    etype = event["type"]

    if etype == "checkout.session.completed":
        sess = event["data"]["object"]
        tier = sess.get("metadata", {}).get("tier", "pro")
        db.set_tier(
            tier,
            stripe_customer_id=sess.get("customer"),
            stripe_subscription_id=sess.get("subscription"),
            email=sess.get("customer_details", {}).get("email", ""),
        )

    elif etype in ("customer.subscription.deleted", "customer.subscription.paused"):
        db.set_tier("free")

    elif etype == "customer.subscription.updated":
        sub_obj = event["data"]["object"]
        if sub_obj.get("status") in ("canceled", "past_due", "unpaid"):
            db.set_tier("free")

    return {"received": True, "type": etype}
