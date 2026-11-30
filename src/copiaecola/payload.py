"""Geração e leitura do PIX copia e cola (BR Code estático)."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Optional, Union

from .emv import InvalidPayloadError, crc16, parse_tlv, tlv
from .keys import normalize_key

PIX_GUI = "br.gov.bcb.pix"
_TXID_RE = re.compile(r"^[A-Za-z0-9]{1,25}$")

Amount = Union[str, int, float, Decimal]


@dataclass(frozen=True)
class PixInfo:
    """Dados lidos de um código PIX.

    Num PIX estático vem ``key``; num PIX dinâmico vem ``url`` (o endereço
    onde o banco busca os dados da cobrança) e ``key`` fica ``None``.
    """

    key: Optional[str]
    name: str
    city: str
    amount: Optional[Decimal] = None
    txid: Optional[str] = None
    description: Optional[str] = None
    unique: bool = False
    url: Optional[str] = None

    @property
    def is_dynamic(self) -> bool:
        return self.url is not None

    def to_dict(self) -> dict:
        """Dados em formato simples (valor como texto), prontos para JSON."""
        return {
            "tipo": "dinamico" if self.is_dynamic else "estatico",
            "chave": self.key,
            "url": self.url,
            "nome": self.name,
            "cidade": self.city,
            "valor": f"{self.amount:.2f}" if self.amount is not None else None,
            "txid": self.txid,
            "descricao": self.description,
            "uso_unico": self.unique,
        }


def _clean_text(text: str, field: str, max_len: int) -> str:
    """Remove acentos e caracteres fora do ASCII imprimível e corta no limite."""
    ascii_text = (
        unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    )
    ascii_text = re.sub(r"[^\x20-\x7E]", "", ascii_text)
    ascii_text = re.sub(r"\s+", " ", ascii_text).strip()
    if not ascii_text:
        raise ValueError(f"O campo {field} ficou vazio depois de limpo")
    return ascii_text[:max_len].rstrip()


def _format_amount(amount: Amount) -> str:
    try:
        value = Decimal(str(amount))
    except InvalidOperation:
        raise ValueError(f"Valor inválido: {amount!r}") from None
    if not value.is_finite() or value <= 0:
        raise ValueError("O valor precisa ser maior que zero")
    text = f"{value.quantize(Decimal('0.01')):.2f}"
    if text == "0.00":
        raise ValueError("O valor precisa ser de pelo menos 0.01")
    if len(text) > 13:
        raise ValueError("Valor grande demais para o BR Code")
    return text


def build_payload(
    key: str,
    name: str,
    city: str,
    amount: Optional[Amount] = None,
    txid: Optional[str] = None,
    description: Optional[str] = None,
    unique: bool = False,
) -> str:
    """Gera o código PIX copia e cola (estático).

    :param key: chave PIX (CPF, CNPJ, e-mail, telefone +55... ou aleatória).
    :param name: nome de quem recebe (até 25 caracteres; acentos são removidos).
    :param city: cidade de quem recebe (até 15 caracteres).
    :param amount: valor em reais (opcional; sem valor, quem paga digita).
    :param txid: identificador da cobrança, até 25 letras/números (opcional).
    :param description: mensagem para quem paga (opcional).
    :param unique: ``True`` marca o código como de uso único.
    """
    _, normalized_key = normalize_key(key)

    account = tlv("00", PIX_GUI) + tlv("01", normalized_key)
    if description:
        account += tlv("02", _clean_text(description, "descrição", 99))
    if len(account) > 99:
        raise ValueError(
            "Chave + descrição passam do limite de 99 caracteres; encurte a descrição"
        )

    if txid is None or txid == "":
        txid_value = "***"
    elif _TXID_RE.match(txid):
        txid_value = txid
    else:
        raise ValueError("O txid deve ter de 1 a 25 letras ou números, sem espaços")

    payload = tlv("00", "01")
    if unique:
        payload += tlv("01", "12")
    payload += tlv("26", account)
    payload += tlv("52", "0000")
    payload += tlv("53", "986")
    if amount is not None:
        payload += tlv("54", _format_amount(amount))
    payload += tlv("58", "BR")
    payload += tlv("59", _clean_text(name, "nome", 25))
    payload += tlv("60", _clean_text(city, "cidade", 15))
    payload += tlv("62", tlv("05", txid_value))
    payload += "6304"
    return payload + crc16(payload)


def parse_payload(code: str) -> PixInfo:
    """Lê um PIX copia e cola, confere o CRC e devolve os dados."""
    code = (code or "").strip()
    if len(code) < 8 or code[-8:-4] != "6304":
        raise InvalidPayloadError("O código não termina com o campo de CRC (6304)")
    expected = crc16(code[:-4])
    if code[-4:].upper() != expected:
        raise InvalidPayloadError(
            f"CRC inválido: o código diz {code[-4:]}, o certo seria {expected}"
        )

    fields = parse_tlv(code[:-8])
    if fields.get("00") != "01":
        raise InvalidPayloadError("Não é um BR Code (campo 00 diferente de 01)")
    if "26" not in fields:
        raise InvalidPayloadError("Não encontrei os dados PIX (campo 26)")

    account = parse_tlv(fields["26"])
    if account.get("00", "").lower() != PIX_GUI:
        raise InvalidPayloadError("O campo 26 não é de PIX (br.gov.bcb.pix)")
    if "01" not in account and "25" not in account:
        raise InvalidPayloadError(
            "Este código não traz nem chave PIX (campo 01) nem URL de PIX dinâmico (campo 25)"
        )

    extra = parse_tlv(fields["62"]) if "62" in fields else {}
    txid = extra.get("05")

    amount = None
    if "54" in fields:
        try:
            amount = Decimal(fields["54"])
        except InvalidOperation:
            raise InvalidPayloadError(f"Valor inválido no código: {fields['54']!r}") from None

    return PixInfo(
        key=account.get("01"),
        url=account.get("25"),
        name=fields.get("59", ""),
        city=fields.get("60", ""),
        amount=amount,
        txid=None if txid in (None, "***") else txid,
        description=account.get("02"),
        unique=fields.get("01") == "12",
    )


def is_valid_payload(code: str) -> bool:
    try:
        parse_payload(code)
    except (InvalidPayloadError, ValueError):
        return False
    return True
