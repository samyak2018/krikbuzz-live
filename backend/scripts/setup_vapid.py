
import base64
from pathlib import Path

from cryptography.hazmat.primitives import serialization


ROOT = Path(__file__).resolve().parents[1]


def encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(
        data
    ).decode("ascii").rstrip("=")


private_key = serialization.load_pem_private_key(
    (ROOT / "private_key.pem").read_bytes(),
    password=None,
)

public_key = private_key.public_key()

public_bytes = public_key.public_bytes(
    encoding=serialization.Encoding.X962,
    format=serialization.PublicFormat.UncompressedPoint,
)

private_bytes = private_key.private_bytes(
    encoding=serialization.Encoding.DER,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
)

env_path = ROOT / ".env"

existing = (
    env_path.read_text(encoding="utf-8")
    if env_path.exists()
    else ""
)

keys = {
    "VAPID_PUBLIC_KEY",
    "VAPID_PRIVATE_KEY",
    "VAPID_SUBJECT",
    "PUSH_ENABLED",
}

lines = [
    line
    for line in existing.splitlines()
    if line.split("=", 1)[0].strip() not in keys
]

lines.extend([
    "",
    "PUSH_ENABLED=true",
    f"VAPID_PUBLIC_KEY={encode(public_bytes)}",
    f"VAPID_PRIVATE_KEY={encode(private_bytes)}",
    "VAPID_SUBJECT=mailto:replace-with-your-email@example.com",
])

env_path.write_text(
    "\n".join(lines) + "\n",
    encoding="utf-8",
)

print("VAPID configuration saved to backend/.env")
print("Replace VAPID_SUBJECT with your real contact email.")
print("Private key has not been printed.")
