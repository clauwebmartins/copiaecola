"""Validação e normalização de chaves PIX (CPF, CNPJ, e-mail, telefone, aleatória)."""

from __future__ import annotations

import re

CPF = "cpf"
CNPJ = "cnpj"
EMAIL = "email"
PHONE = "telefone"
EVP = "aleatoria"


class InvalidKeyError(ValueError):
    """A chave PIX não é válida."""


_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
_PHONE_RE = re.compile(r"^\+55\d{10,11}$")
_EVP_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$"
)
_CNPJ_RE = re.compile(r"^[0-9A-Z]{12}\d{2}$")


def _cpf_is_valid(digits: str) -> bool:
    if len(digits) != 11 or not digits.isdigit() or digits == digits[0] * 11:
        return False
    for size in (9, 10):
        total = sum(int(d) * w for d, w in zip(digits[:size], range(size + 1, 1, -1)))
        check = (total * 10) % 11 % 10
        if check != int(digits[size]):
            return False
    return True


def _cnpj_is_valid(value: str) -> bool:
    """Valida CNPJ numérico e o novo CNPJ alfanumérico (Receita Federal, 2026).

    Cada caractere vale ``ord(c) - 48`` (então '0'-'9' valem 0-9 e 'A'-'Z'
    valem 17-42); os dois dígitos verificadores continuam numéricos.
    """
    if not _CNPJ_RE.match(value) or value == value[0] * 14:
        return False
    weights = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    for size in (12, 13):
        total = sum(
            (ord(c) - 48) * w for c, w in zip(value[:size], weights[13 - size :])
        )
        remainder = total % 11
        check = 0 if remainder < 2 else 11 - remainder
        if check != int(value[size]):
            return False
    return True


def normalize_key(key: str) -> tuple[str, str]:
    """Identifica o tipo da chave e devolve ``(tipo, chave_normalizada)``.

    Telefones precisam começar com ``+55`` (sem o ``+``, 11 dígitos seriam
    confundidos com CPF).

    >>> normalize_key("529.982.247-25")
    ('cpf', '52998224725')
    """
    if not isinstance(key, str) or not key.strip():
        raise InvalidKeyError("A chave PIX está vazia")
    raw = key.strip()

    if _EVP_RE.match(raw.lower()):
        return EVP, raw.lower()

    if "@" in raw:
        email = raw.lower()
        if len(email) > 77 or not _EMAIL_RE.match(email):
            raise InvalidKeyError(f"E-mail inválido: {key!r}")
        return EMAIL, email

    if raw.startswith("+"):
        phone = "+" + re.sub(r"\D", "", raw)
        if not _PHONE_RE.match(phone):
            raise InvalidKeyError(
                f"Telefone inválido: {key!r} (use +55, DDD e número, ex.: +5511912345678)"
            )
        return PHONE, phone

    compact = re.sub(r"[.\-/\s]", "", raw).upper()
    if len(compact) == 11 and compact.isdigit():
        if not _cpf_is_valid(compact):
            raise InvalidKeyError(f"CPF inválido: {key!r}")
        return CPF, compact
    if len(compact) == 14:
        if not _cnpj_is_valid(compact):
            raise InvalidKeyError(f"CNPJ inválido: {key!r}")
        return CNPJ, compact

    raise InvalidKeyError(
        f"Não reconheci a chave {key!r}: use CPF, CNPJ, e-mail, telefone (+55...) ou chave aleatória"
    )


def key_type(key: str) -> str:
    """Devolve só o tipo da chave (``cpf``, ``cnpj``, ``email``, ``telefone`` ou ``aleatoria``)."""
    return normalize_key(key)[0]


def is_valid_key(key: str) -> bool:
    try:
        normalize_key(key)
    except InvalidKeyError:
        return False
    return True
