"""copiaecola: gere e valide o PIX copia e cola (BR Code) sem dependências."""

from .emv import InvalidPayloadError, crc16
from .keys import InvalidKeyError, is_valid_key, key_type, normalize_key
from .payload import PixInfo, build_payload, is_valid_payload, parse_payload

__version__ = "0.2.0"

__all__ = [
    "InvalidKeyError",
    "InvalidPayloadError",
    "PixInfo",
    "build_payload",
    "crc16",
    "is_valid_key",
    "is_valid_payload",
    "key_type",
    "normalize_key",
    "parse_payload",
]
