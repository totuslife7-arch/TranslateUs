"""
TranslateUs Stripe Webhook — handles payments, room creation, and session extensions.
Endpoints:
  POST /              Stripe webhook (checkout.session.completed)
  POST /create-checkout   Create a Checkout Session for new session or extension
  GET  /session-status    Poll room extension status
  GET  /health            Health check

Zero data retention — all state is in-memory.
"""

import os
import json
import hashlib
import hmac
import base64
import time
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

import stripe

# ─── Configuration ────────────────────────────────────────────────────
stripe.api_key = os.environ.get("STRIPE_SECRET_KEY", "")
LIVEKIT_API_KEY = os.environ.get("LIVEKIT_API_KEY", "APIfkeLxNArZVtE")
LIVEKIT_API_SECRET = os.environ.get("LIVEKIT_API_SECRET", "")
LIVEKIT_URL = os.environ.get(
    "LIVEKIT_URL",
    "wss://totus-telehealth-91yi7w7u.canada.rtc.livekit.cloud"
)
WEB_DOMAIN = os.environ.get("WEB_DOMAIN", "https://translateus.totuslife.org")

# Pricing — mirrors what's on the frontend
PRICING = {
    5: 1.99, 10: 2.99, 15: 3.99, 20: 4.99, 25: 5.99,
    30: 6.99, 45: 9.99, 60: 12.99, 120: 24.99,
}
EXTEND_PRICING = {5: 1.99, 10: 2.99, 15: 3.99, 30: 6.99}

# In-memory extension state {room_name: total_extended_minutes}
extensions = {}


# ─── Helpers ───────────────────────────────────────────────────────────
def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def _livekit_token(claims: dict, exp_seconds: int = 300) -> str:
    """Generate a LiveKit API JWT."""
    now = int(time.time())
    header = _b64url(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    payload = {
        "iss": LIVEKIT_API_KEY,
        "sub": LIVEKIT_API_KEY,
        "exp": now + exp_seconds,
        "nbf": now - 10,
        "jti": f"tu-{int(time.time())}",
    }
    payload.update(claims)
    payload_b64 = _b64url(json.dumps(payload).encode())
    sig = _b64url(
        hmac.new(
            LIVEKIT_API_SECRET.encode(),
            f"{header}.{payload_b64}".encode(),
            hashlib.sha256,
        ).digest()
    )
    return f"{header}.{payload_b64}.{sig}"


def _livekit_api_url(path: str) -> str:
    """Convert wss://... to https://... for REST calls."""
    base = LIVEKIT_URL.replace("wss://", "https://")
    # Strip region path segment if present (e.g. /canada.rtc.)
    parts = base.split("/")
    if len(parts) > 3 and len(parts[3].split(".")) > 2:
        base = parts[0] + "//" + parts[2]
    return base + path


def create_livekit_room(room_name: str, metadata: dict = None) -> str:
    """Create a room via LiveKit Cloud API."""
    token = _livekit_token({"video": {"roomCreate": True, "roomList": True}})
    body = {
        "name": room_name,
        "empty_timeout": 60,
    }
    if metadata:
        body["metadata"] = json.dumps(metadata)

    req = urllib.request.Request(
        _livekit_api_url("/twirp/livekit.RoomService/CreateRoom"),
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        result = json.loads(resp.read().decode())
    return result.get("name", room_name)


def update_room_metadata(room_name: str, metadata: dict):
    """Update room metadata (used to extend session)."""
    token = _livekit_token({"video": {"roomCreate": True, "roomList": True, "roomAdmin": True}})
    req = urllib.request.Request(
        _livekit_api_url("/twirp/livekit.RoomService/UpdateRoomMetadata"),
        data=json.dumps({
            "room": room_name,
            "metadata": json.dumps(metadata),
        }).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())


# ─── Webhook Handler ───────────────────────────────────────────────────
class WebhookHandler(BaseHTTPRequestHandler):
    """HTTP request handler with path routing."""

    # ── CORS ──────────────────────────────────────────────────────────
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", 0))
        return self.rfile.read(length)

    def _json_response(self, code: int, data: dict):
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def _text_response(self, code: int, text: str):
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(text.encode())

    # ── POST / ── Stripe webhook ─────────────────────────────────────
    def _handle_webhook(self, body: bytes):
        sig_header = self.headers.get("Stripe-Signature", "")
        webhook_secret = os.environ.get("STRIPE_WEBHOOK_SECRET", "")

        if webhook_secret:
            try:
                event = stripe.Webhook.construct_event(body, sig_header, webhook_secret)
            except stripe.error.SignatureVerificationError:
                self._text_response(400, "Signature verification failed")
                return
        else:
            event = json.loads(body.decode())

        if event.get("type") == "checkout.session.completed":
            session = event["data"]["object"]
            metadata = session.get("metadata", {})
            mode = metadata.get("mode", "new")
            client_ref = session.get("client_reference_id", "")
            session_id = client_ref or session.get("id", "unknown")

            if mode == "extend":
                # ── Extend an existing session ──
                room = metadata.get("room", session_id.replace("extend_", "").rsplit("_", 1)[0] if session_id.startswith("extend_") else session_id)
                minutes = int(metadata.get("minutes", 5))
                try:
                    # Record the extension
                    extensions[room] = extensions.get(room, 0) + minutes
                    # Update room metadata with extended duration
                    update_room_metadata(room, {
                        "purpose": "TranslateUs session (extended)",
                        "total_minutes": minutes,
                    })
                    print(f"Session {session_id}: extended room={room} by {minutes}min")
                except Exception as e:
                    print(f"Extension error for {session_id}: {e}")
                    self._text_response(500, f"Extension failed: {e}")
                    return
            else:
                # ── New session — create room ──
                from_lang = metadata.get("from_lang", "en")
                to_lang = metadata.get("to_lang", "fr")
                duration = int(metadata.get("duration", "15"))
                room_name = f"tu-{session_id}"
                try:
                    create_livekit_room(room_name, {
                        "purpose": "TranslateUs session",
                        "from_lang": from_lang,
                        "to_lang": to_lang,
                        "duration_min": duration,
                    })
                    print(f"Session {session_id}: room={room_name} created ({duration}min)")
                except Exception as e:
                    print(f"Room creation error for {session_id}: {e}")
                    self._text_response(500, f"Room creation failed: {e}")
                    return

        self._text_response(200, "OK")

    # ── POST /create-checkout ────────────────────────────────────────
    def _handle_create_checkout(self, body: bytes):
        try:
            data = json.loads(body.decode())
        except json.JSONDecodeError:
            self._json_response(400, {"error": "Invalid JSON"})
            return

        room = data.get("room", "")
        minutes = int(data.get("minutes", 15))
        from_lang = data.get("from_lang", "en")
        to_lang = data.get("to_lang", "fr")
        mode = data.get("mode", "new")

        if mode == "extend":
            price = EXTEND_PRICING.get(minutes)
            if not price:
                self._json_response(400, {"error": f"No pricing for {minutes}min extension"})
                return
        else:
            price = PRICING.get(minutes)
            if not price:
                self._json_response(400, {"error": f"No pricing for {minutes}min"})
                return

        # Create Stripe Checkout Session
        session_data = {
            "mode": "payment",
            "line_items": [{
                "price_data": {
                    "currency": "usd",
                    "product_data": {
                        "name": f"TranslateUs {'extension' if mode == 'extend' else 'session'} — {minutes} min",
                    },
                    "unit_amount": int(price * 100),
                },
                "quantity": 1,
            }],
            "metadata": {
                "mode": mode,
                "room": room,
                "minutes": str(minutes),
                "from_lang": from_lang,
                "to_lang": to_lang,
            },
            "success_url": f"{WEB_DOMAIN}/confirmation.html?session_id={{CHECKOUT_SESSION_ID}}&room={room}&minutes={minutes}&mode={mode}",
            "cancel_url": f"{WEB_DOMAIN}/session.html?room={room}",
        }

        try:
            checkout_session = stripe.checkout.Session.create(**session_data)
            self._json_response(200, {"url": checkout_session.url})
        except stripe.error.StripeError as e:
            print(f"Stripe error creating checkout: {e}")
            self._json_response(500, {"error": str(e)})

    # ── GET /session-status ──────────────────────────────────────────
    def _handle_session_status(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        room = params.get("room", [""])[0]
        if not room:
            self._json_response(400, {"error": "room parameter required"})
            return
        extended = extensions.get(room, 0)
        self._json_response(200, {
            "room": room,
            "extended_minutes": extended,
        })

    # ── Routing ──────────────────────────────────────────────────────
    def do_POST(self):
        parsed = urlparse(self.path)
        body = self._read_body()

        if parsed.path == "/create-checkout":
            self._handle_create_checkout(body)
        elif parsed.path == "/":
            self._handle_webhook(body)
        else:
            self._text_response(404, "Not found")

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/health":
            self._json_response(200, {"status": "ok"})
        elif parsed.path == "/session-status":
            self._handle_session_status()
        else:
            self._text_response(404, "Not found")


# ─── Main ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), WebhookHandler)
    print(f"TranslateUs webhook listening on :{port}")
    server.serve_forever()