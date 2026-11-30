"""Linha de comando: ``copiaecola gerar``, ``copiaecola ler`` e ``copiaecola chave``."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__
from .emv import InvalidPayloadError
from .keys import InvalidKeyError, normalize_key
from .payload import build_payload, parse_payload


def _cmd_gerar(args: argparse.Namespace) -> int:
    code = build_payload(
        key=args.chave,
        name=args.nome,
        city=args.cidade,
        amount=args.valor,
        txid=args.txid,
        description=args.descricao,
        unique=args.unico,
    )
    print(code)
    if args.qr:
        try:
            import qrcode  # type: ignore
        except ImportError:
            print(
                "Para salvar o QR Code instale o extra: pip install \"copiaecola[qr]\"",
                file=sys.stderr,
            )
            return 1
        qrcode.make(code).save(args.qr)
        print(f"QR Code salvo em {args.qr}", file=sys.stderr)
    return 0


def _cmd_ler(args: argparse.Namespace) -> int:
    info = parse_payload(args.codigo)
    if args.json:
        print(json.dumps(info.to_dict(), ensure_ascii=False, indent=2))
        return 0
    print(f"Tipo:      {'dinâmico' if info.is_dynamic else 'estático'}")
    if info.key:
        print(f"Chave:     {info.key}")
    if info.url:
        print(f"URL:       {info.url}")
    print(f"Nome:      {info.name}")
    print(f"Cidade:    {info.city}")
    print(f"Valor:     {info.amount if info.amount is not None else '(quem paga digita)'}")
    print(f"Txid:      {info.txid or '(nenhum)'}")
    if info.description:
        print(f"Descrição: {info.description}")
    print(f"Uso único: {'sim' if info.unique else 'não'}")
    return 0


def _cmd_chave(args: argparse.Namespace) -> int:
    kind, normalized = normalize_key(args.chave)
    print(f"{kind}: {normalized}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="copiaecola", description="Gere e valide o PIX copia e cola (BR Code)."
    )
    parser.add_argument("--version", action="version", version=f"copiaecola {__version__}")
    sub = parser.add_subparsers(dest="comando", required=True)

    gerar = sub.add_parser("gerar", help="gera um PIX copia e cola")
    gerar.add_argument("--chave", required=True, help="CPF, CNPJ, e-mail, +55... ou chave aleatória")
    gerar.add_argument("--nome", required=True, help="nome de quem recebe (até 25 caracteres)")
    gerar.add_argument("--cidade", required=True, help="cidade de quem recebe (até 15 caracteres)")
    gerar.add_argument("--valor", help="valor em reais, ex.: 19.90")
    gerar.add_argument("--txid", help="identificador da cobrança (até 25 letras/números)")
    gerar.add_argument("--descricao", help="mensagem para quem paga")
    gerar.add_argument("--unico", action="store_true", help="marca o código como de uso único")
    gerar.add_argument("--qr", metavar="ARQUIVO.png", help="salva também o QR Code (precisa de copiaecola[qr])")
    gerar.set_defaults(func=_cmd_gerar)

    ler = sub.add_parser("ler", help="lê e confere um PIX copia e cola")
    ler.add_argument("codigo", help="o código copia e cola (entre aspas)")
    ler.add_argument("--json", action="store_true", help="mostra o resultado em JSON")
    ler.set_defaults(func=_cmd_ler)

    chave = sub.add_parser("chave", help="identifica e valida uma chave PIX")
    chave.add_argument("chave")
    chave.set_defaults(func=_cmd_chave)
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (InvalidKeyError, InvalidPayloadError, ValueError) as exc:
        print(f"Erro: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
