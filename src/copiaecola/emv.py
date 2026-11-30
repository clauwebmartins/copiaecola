"""Codificação TLV (EMV) e CRC16 usados no BR Code do PIX."""

from __future__ import annotations

from typing import Dict


class InvalidPayloadError(ValueError):
    """O código PIX (copia e cola) está malformado ou com CRC inválido."""


def crc16(data: str) -> str:
    """CRC-16/CCITT-FALSE (polinômio 0x1021, valor inicial 0xFFFF).

    Retorna 4 caracteres hexadecimais em maiúsculas, como exige o BR Code.
    """
    crc = 0xFFFF
    for byte in data.encode("utf-8"):
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return f"{crc:04X}"


def tlv(field_id: str, value: str) -> str:
    """Monta um campo ID + tamanho (2 dígitos) + valor."""
    if len(field_id) != 2 or not field_id.isdigit():
        raise ValueError(f"ID de campo inválido: {field_id!r}")
    size = len(value.encode("utf-8"))
    if size == 0:
        raise ValueError(f"O campo {field_id} não pode ser vazio")
    if size > 99:
        raise ValueError(
            f"O campo {field_id} tem {size} caracteres; o máximo é 99"
        )
    return f"{field_id}{size:02d}{value}"


def parse_tlv(data: str) -> Dict[str, str]:
    """Lê uma sequência de campos TLV e devolve {id: valor}."""
    fields: Dict[str, str] = {}
    i = 0
    while i < len(data):
        header = data[i : i + 4]
        if len(header) < 4 or not header.isdigit():
            raise InvalidPayloadError(f"Campo malformado na posição {i}")
        field_id, size = header[:2], int(header[2:])
        value = data[i + 4 : i + 4 + size]
        if len(value) != size:
            raise InvalidPayloadError(
                f"O campo {field_id} diz ter {size} caracteres, mas o código acaba antes"
            )
        fields[field_id] = value
        i += 4 + size
    return fields
