"""
TranslateUs Stripe Webhook — receives checkout.session.completed events
Creates a LiveKit room and dispatches the translator agent after payment.

Deploy as a standalone Fly service or Cloudflare Worker.
"""

import os
import json
import hashlib
import hmac
import base64
import time
import urllib.request

import stripe
from http.server import HTTPServer, BaseHTTPRequestHandler

stripe.api_key = os.environ.get("STRIPE_SECRET_KEY", "")
LIVEKIT_API_KEY = os.environ.get("LIVEKIT_API_KEY", "APIfkeLxNArZVtE")
LIVEKIT_API_SECRET = os.environ.get("LIVEKIT_API_SECRET", "")
LIVEKIT_URL = os.environ.get(
    "LIVEKIT_URL",
    "wss://totus-telehealth-91yi7w7u.canada.rtc.livekit.cloud"
)
WEB_DOMAIN = os.environ.get("WEB_DOMAIN", "https://translateus.totuslife.org")


def create_livekit_room(session_id: str, from_lang: str, to_lang: str, duration_min: int) -> str:
    """Create a LiveKit room and return the room name."""
    import json, time, hmac, hashlib, base64, urllib.request

    room_name = f"tu-{session_id}"

    # Generate a LiveKit token for creating rooms
    def b64url(data: bytes) -> str:
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

    now = int(time.time())
    header = b64url(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    payload = b64url(json.dumps({
        "iss": LIVEKIT_API_KEY,
        "sub": LIVEKIT_API_KEY,
        "video": {"roomCreate": True, "roomList": True},
        "exp": now + 300,
        "nbf": now - 10,
        "jti": f"wh-{session_id}",
    }).encode())
    sig = b64url(hmac.new(
        LIVEKIT_API_SECRET.encode(),
        f"{header}.{payload}".encode(),
        hashlib.sha256
    ).digest())
    token = f"{header}.{payload}.{sig}"

    # Use the LiveKit Cloud Twirp API to create the room
    req = urllib.request.Request(
        f"{LIVEKIT_URL.replace('wss://', 'https://').replace('/canada.rtc.', '/')}/twirp/livekit.RoomService/CreateRoom",
        data=json.dumps({
            "name": room_name,
            "empty_timeout": 60,  # auto-destroy after 60s empty
            "metadata": json.dumps({
                "purpose": "TranslateUs session",
                "from_lang": from_lang,
                "to_lang": to_lang,
                "duration_min": duration_min,
            }),
        }).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            result = json.loads(resp.read().decode())
            print(f"Room created: {result.get('name', room_name)}")
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"Room creation error: {e.code} {body[:200]}")
        raise

    return room_name


class WebhookHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length)

        # Verify Stripe signature
        sig_header = self.headers.get('Stripe-Signature', '')
        webhook_secret = os.environ.get('STRIPE_WEBHOOK_SECRET', '')

        if webhook_secret:
            try:
                event = stripe.Webhook.construct_event(
                    body, sig_header, webhook_secret
                )
            except stripe.error.SignatureVerificationError:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b'Signature verification failed')
                return
        else:
            # Dev mode — no verification
            event = json.loads(body.decode())

        # Handle the event
        if event.get('type') == 'checkout.session.completed':
            session = event['data']['object']

            # Extract session details from metadata
            metadata = session.get('metadata', {})
            from_lang = metadata.get('from_lang', 'en')
            to_lang = metadata.get('to_lang', 'fr')
            duration = int(metadata.get('duration', '15'))
            client_ref = session.get('client_reference_id', '')
            session_id = client_ref or session.get('id', 'unknown')

            # Create LiveKit room
            try:
                room_name = create_livekit_room(session_id, from_lang, to_lang, duration)
                print(f"Session {session_id}: room={room_name} created")

                # The room is created — the agent dispatcher will pick it up
                # via LiveKit's agent dispatch mechanism
            except Exception as e:
                print(f"Failed to create room for session {session_id}: {e}")
                self.send_response(500)
                self.end_headers()
                return

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'OK')

    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
            return

        self.send_response(404)
        self.end_headers()


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    server = HTTPServer(('0.0.0.0', port), WebhookHandler)
    print(f"Stripe webhook listening on :{port}")
    server.serve_forever()