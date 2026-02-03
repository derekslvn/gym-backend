from django.core import signing
from django.conf import settings

# 15 seconds like your Flutter refresh
QR_TTL_SECONDS = 15


def generate_qr_token(member_id: int) -> str:
    # Signed token: cannot be forged, expires by max_age on validation
    payload = {"member_id": int(member_id)}
    return signing.dumps(payload, salt=getattr(settings, "QR_SALT", "gym-qr-salt"))


def validate_qr_token(token: str) -> dict:
    # Raises signing.BadSignature / SignatureExpired if invalid
    return signing.loads(
        token,
        salt=getattr(settings, "QR_SALT", "gym-qr-salt"),
        max_age=QR_TTL_SECONDS,
    )
