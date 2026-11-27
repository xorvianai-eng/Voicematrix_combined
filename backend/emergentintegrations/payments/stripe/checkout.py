"""Local stub for emergentintegrations.payments.stripe.checkout.
If a real Stripe key is set, calls Stripe directly.
If key is the Emergent placeholder, returns a mock checkout session.
"""
import os
import uuid
import logging

logger = logging.getLogger(__name__)


class CheckoutSessionRequest:
    def __init__(self, amount, currency, success_url, cancel_url, metadata=None):
        self.amount = amount
        self.currency = currency
        self.success_url = success_url
        self.cancel_url = cancel_url
        self.metadata = metadata or {}


class CheckoutSessionResponse:
    def __init__(self, session_id, url):
        self.session_id = session_id
        self.url = url


class StripeCheckout:
    def __init__(self, api_key, webhook_url):
        self.api_key = api_key
        self.webhook_url = webhook_url

    async def create_checkout_session(self, req):
        real_key = self.api_key and not self.api_key.startswith("sk_test_emergent")
        if real_key:
            try:
                import stripe
                stripe.api_key = self.api_key
                session = stripe.checkout.Session.create(
                    mode="payment",
                    line_items=[{
                        "price_data": {
                            "currency": req.currency.lower(),
                            "unit_amount": int(round(req.amount * 100)),
                            "product_data": {"name": "VoiceMatrix Purchase"},
                        },
                        "quantity": 1,
                    }],
                    success_url=req.success_url,
                    cancel_url=req.cancel_url,
                    metadata=req.metadata,
                )
                return CheckoutSessionResponse(session_id=session.id, url=session.url)
            except Exception as e:
                logger.error(f"[STRIPE] checkout failed: {e}")
                raise

        fake_id = f"cs_test_local_{uuid.uuid4().hex[:16]}"
        fake_url = req.success_url.replace("{CHECKOUT_SESSION_ID}", fake_id)
        fake_url += ("&" if "?" in fake_url else "?") + "mock=1"
        logger.warning(f"[STRIPE STUB] Mock checkout: {fake_id} -> {fake_url}")
        return CheckoutSessionResponse(session_id=fake_id, url=fake_url)
