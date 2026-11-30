import os
import sys
import unittest
from decimal import Decimal

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from copiaecola import (  # noqa: E402
    InvalidKeyError,
    InvalidPayloadError,
    build_payload,
    crc16,
    is_valid_key,
    is_valid_payload,
    key_type,
    normalize_key,
    parse_payload,
)
from copiaecola.cli import main  # noqa: E402

# Exemplo do Manual de Padrões para Iniciação do Pix (Banco Central).
BCB_EXAMPLE = (
    "00020126580014br.gov.bcb.pix0136123e4567-e12b-12d1-a456-426655440000"
    "5204000053039865802BR5913Fulano de Tal6008BRASILIA62070503***63041D3D"
)


class TestCrc(unittest.TestCase):
    def test_check_value(self):
        # Valor de referência do CRC-16/CCITT-FALSE.
        self.assertEqual(crc16("123456789"), "29B1")

    def test_bcb_example(self):
        self.assertEqual(crc16(BCB_EXAMPLE[:-4]), "1D3D")


class TestKeys(unittest.TestCase):
    def test_cpf(self):
        self.assertEqual(normalize_key("529.982.247-25"), ("cpf", "52998224725"))
        self.assertFalse(is_valid_key("529.982.247-26"))
        self.assertFalse(is_valid_key("111.111.111-11"))

    def test_cnpj_numeric(self):
        self.assertEqual(normalize_key("11.222.333/0001-81"), ("cnpj", "11222333000181"))
        self.assertFalse(is_valid_key("11.222.333/0001-82"))

    def test_cnpj_alphanumeric(self):
        self.assertEqual(normalize_key("12.ABC.345/01DE-35"), ("cnpj", "12ABC34501DE35"))
        self.assertEqual(key_type("12abc34501de35"), "cnpj")
        self.assertFalse(is_valid_key("12.ABC.345/01DE-36"))

    def test_email(self):
        self.assertEqual(normalize_key("Contato@Loja.com.br"), ("email", "contato@loja.com.br"))
        self.assertFalse(is_valid_key("sem-arroba.com"))

    def test_phone(self):
        self.assertEqual(normalize_key("+55 (11) 91234-5678"), ("telefone", "+5511912345678"))
        self.assertFalse(is_valid_key("+1 555 1234567"))

    def test_evp(self):
        evp = "123E4567-E12B-12D1-A456-426655440000"
        self.assertEqual(normalize_key(evp), ("aleatoria", evp.lower()))

    def test_unknown(self):
        with self.assertRaises(InvalidKeyError):
            normalize_key("abc")
        with self.assertRaises(InvalidKeyError):
            normalize_key("   ")


class TestBuild(unittest.TestCase):
    def test_reproduces_bcb_example(self):
        code = build_payload(
            key="123e4567-e12b-12d1-a456-426655440000",
            name="Fulano de Tal",
            city="BRASILIA",
        )
        self.assertEqual(code, BCB_EXAMPLE)

    def test_round_trip_with_all_fields(self):
        code = build_payload(
            key="+5511912345678",
            name="Loja da María Conceição Ltda",
            city="São João del-Rei",
            amount="49.9",
            txid="PEDIDO123",
            description="Pedido 123",
            unique=True,
        )
        info = parse_payload(code)
        self.assertEqual(info.key, "+5511912345678")
        self.assertEqual(info.name, "Loja da Maria Conceicao L")  # 25 caracteres
        self.assertEqual(info.city, "Sao Joao del-Re")  # 15 caracteres
        self.assertEqual(info.amount, Decimal("49.90"))
        self.assertEqual(info.txid, "PEDIDO123")
        self.assertEqual(info.description, "Pedido 123")
        self.assertTrue(info.unique)

    def test_amount_rules(self):
        base = dict(key="contato@loja.com.br", name="Loja", city="Recife")
        self.assertIn("540510.00", build_payload(amount=10, **base))
        for bad in ("0", "-1", "abc", "0.001"):
            with self.assertRaises(ValueError, msg=bad):
                build_payload(amount=bad, **base)

    def test_invalid_txid(self):
        with self.assertRaises(ValueError):
            build_payload("contato@loja.com.br", "Loja", "Recife", txid="com espaco")

    def test_description_too_long(self):
        with self.assertRaises(ValueError):
            build_payload(
                "123e4567-e12b-12d1-a456-426655440000", "Loja", "Recife",
                description="x" * 60,
            )


class TestParse(unittest.TestCase):
    def test_bcb_example(self):
        info = parse_payload(BCB_EXAMPLE)
        self.assertEqual(info.key, "123e4567-e12b-12d1-a456-426655440000")
        self.assertEqual(info.name, "Fulano de Tal")
        self.assertEqual(info.city, "BRASILIA")
        self.assertIsNone(info.amount)
        self.assertIsNone(info.txid)

    def test_bad_crc(self):
        broken = BCB_EXAMPLE[:-4] + "0000"
        with self.assertRaises(InvalidPayloadError):
            parse_payload(broken)
        self.assertFalse(is_valid_payload(broken))

    def test_lowercase_crc_is_accepted(self):
        self.assertTrue(is_valid_payload(BCB_EXAMPLE[:-4] + "1d3d"))

    def test_garbage(self):
        for bad in ("", "abc", "6304ABCD"):
            self.assertFalse(is_valid_payload(bad), bad)


class TestCli(unittest.TestCase):
    def test_commands_return_codes(self):
        self.assertEqual(main(["chave", "529.982.247-25"]), 0)
        self.assertEqual(main(["ler", BCB_EXAMPLE]), 0)
        self.assertEqual(
            main(["gerar", "--chave", "contato@loja.com.br", "--nome", "Loja", "--cidade", "Recife"]),
            0,
        )
        self.assertEqual(main(["chave", "abc"]), 2)


if __name__ == "__main__":
    unittest.main()
