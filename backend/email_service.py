import os
import logging
import httpx
from html import escape
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

EMAIL_BASE_URL = "https://integrations.emergentagent.com"
EMAIL_KEY = os.environ["EMERGENT_EMAIL_KEY"]
EMAIL_FROM_NAME = os.environ["EMAIL_FROM_NAME"]
EMAIL_REPLY_TO = os.environ.get("EMAIL_REPLY_TO")


async def _send(*, to: str, subject: str, html: str) -> str | None:
    if "<form" in html.lower() or "<input" in html.lower():
        raise ValueError("Email must not contain forms or inputs")
    payload = {"to": [to], "subject": subject, "html": html, "from_name": EMAIL_FROM_NAME}
    if EMAIL_REPLY_TO:
        payload["contact_email"] = EMAIL_REPLY_TO
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.post(
                f"{EMAIL_BASE_URL}/api/v1/email/send",
                headers={"X-Email-Key": EMAIL_KEY},
                json=payload,
            )
        resp.raise_for_status()
        return resp.json().get("id")
    except Exception as e:
        logger.error(f"Email send error: {e}")
        return None


def _wrap(title: str, body_html: str) -> str:
    return (
        f'<table role="presentation" width="100%" style="background:#0A0D0B;padding:0;margin:0">'
        f'<tr><td align="center" style="padding:32px 16px">'
        f'<table role="presentation" width="560" style="background:#111814;border:1px solid #2A362D;'
        f'border-radius:16px;overflow:hidden;font-family:Arial,Helvetica,sans-serif">'
        f'<tr><td style="padding:28px 32px;border-bottom:1px solid #2A362D">'
        f'<span style="color:#D4AF37;font-size:20px;font-weight:700;letter-spacing:1px">VoiceMatrix AI</span>'
        f'<span style="color:#8A998F;font-size:12px;display:block;margin-top:2px">Voice-frequency wellness</span>'
        f'</td></tr>'
        f'<tr><td style="padding:32px">'
        f'<h1 style="color:#F0F4F1;font-size:22px;margin:0 0 16px">{escape(title)}</h1>'
        f'<div style="color:#C6D0C9;font-size:15px;line-height:1.7">{body_html}</div>'
        f'</td></tr>'
        f'<tr><td style="padding:20px 32px;border-top:1px solid #2A362D;color:#6E7B72;font-size:12px">'
        f'Sent by VoiceMatrix AI. We never ask for your password or payment details by email. '
        f'Reports are wellness risk indicators, not a medical diagnosis.'
        f'</td></tr></table></td></tr></table>'
    )


async def send_verification_email(to: str, name: str, link: str):
    body = (
        f"<p>Hi {escape(name)},</p>"
        f"<p>Welcome to VoiceMatrix AI. Please confirm your email to activate your account and "
        f"unlock your free Physical Health Mapping scan.</p>"
        f'<p style="margin:28px 0"><a href="{escape(link)}" '
        f'style="background:#D4AF37;color:#0A0D0B;text-decoration:none;padding:14px 28px;'
        f'border-radius:999px;font-weight:700;display:inline-block">Verify my email</a></p>'
        f'<p style="color:#8A998F;font-size:13px">This link expires in 24 hours.</p>'
    )
    return await _send(to=to, subject="Verify your VoiceMatrix AI email", html=_wrap("Confirm your email", body))


async def send_reset_email(to: str, name: str, link: str):
    body = (
        f"<p>Hi {escape(name)},</p>"
        f"<p>We received a request to reset your VoiceMatrix AI password. Click below to choose a new one.</p>"
        f'<p style="margin:28px 0"><a href="{escape(link)}" '
        f'style="background:#D4AF37;color:#0A0D0B;text-decoration:none;padding:14px 28px;'
        f'border-radius:999px;font-weight:700;display:inline-block">Reset password</a></p>'
        f'<p style="color:#8A998F;font-size:13px">This link expires in 1 hour. If you did not request '
        f'this, you can safely ignore this email.</p>'
    )
    return await _send(to=to, subject="Reset your VoiceMatrix AI password", html=_wrap("Reset your password", body))


async def send_receipt_email(to: str, name: str, title: str, amount, link: str):
    amt = f"₹{float(amount or 0):,.2f}"
    btn = (
        f'<p style="margin:28px 0"><a href="{escape(link)}" '
        f'style="background:#D4AF37;color:#0A0D0B;text-decoration:none;padding:14px 28px;'
        f'border-radius:999px;font-weight:700;display:inline-block">Open your content</a></p>'
        if link else
        f'<p style="color:#8A998F;font-size:13px">Your download link will be added to '
        f'"My purchases" shortly.</p>'
    )
    body = (
        f"<p>Hi {escape(name)},</p>"
        f"<p>Thank you for your purchase. Here is your receipt:</p>"
        f'<table role="presentation" width="100%" style="border-collapse:collapse;margin:16px 0">'
        f'<tr><td style="padding:10px 0;border-bottom:1px solid #2A362D;color:#8A998F">Item</td>'
        f'<td style="padding:10px 0;border-bottom:1px solid #2A362D;color:#F0F4F1;text-align:right">{escape(title)}</td></tr>'
        f'<tr><td style="padding:10px 0;color:#8A998F">Amount paid</td>'
        f'<td style="padding:10px 0;color:#D4AF37;text-align:right;font-weight:700">{amt}</td></tr>'
        f'</table>'
        f"{btn}"
        f'<p style="color:#8A998F;font-size:13px">You can re-download anytime from '
        f'<b>Dashboard → My purchases</b>.</p>'
    )
    return await _send(to=to, subject="Your VoiceMatrix AI purchase receipt", html=_wrap("Purchase confirmed", body))
