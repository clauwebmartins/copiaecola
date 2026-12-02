# copiaecola

[![PyPI](https://img.shields.io/pypi/v/copiaecola.svg)](https://pypi.org/project/copiaecola/)
[![Python](https://img.shields.io/badge/python-3.10%20a%203.14-blue.svg)](https://pypi.org/project/copiaecola/)
[![testes](https://github.com/clauwebmartins/copiaecola/actions/workflows/tests.yml/badge.svg)](https://github.com/clauwebmartins/copiaecola/actions/workflows/tests.yml)
[![licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue.svg)](LICENSE)

Gere e valide o **PIX copia e cola** (BR Code) em Python, **sem dependências**.

- Gera o código PIX estático com chave, nome, cidade, valor, txid e descrição
- Lê um código copia e cola (estático ou **dinâmico**) e confere o CRC
- Valida chaves PIX: CPF, CNPJ (inclusive o **novo CNPJ alfanumérico**), e-mail, telefone e chave aleatória
- Linha de comando pronta (`copiaecola gerar`, `copiaecola ler`, `copiaecola chave`)
- QR Code opcional (`pip install "copiaecola[qr]"`)

> *English: dependency-free Python library and CLI to generate and parse Brazilian PIX "copia e cola" (EMV BR Code) payloads and validate PIX keys, including the new alphanumeric CNPJ.*

## Instalação

```bash
pip install copiaecola            # só a biblioteca e o comando
pip install "copiaecola[qr]"      # + geração de imagem do QR Code
```

## Uso em Python

```python
from copiaecola import build_payload, parse_payload

codigo = build_payload(
    key="+5511912345678",
    name="Loja da Maria",
    city="São Paulo",
    amount="49.90",
    txid="PEDIDO123",
)
print(codigo)  # cole no app do banco ou transforme em QR Code

info = parse_payload(codigo)
print(info.name, info.amount)  # Loja da Maria 49.90
```

Validar uma chave:

```python
from copiaecola import is_valid_key, normalize_key

is_valid_key("529.982.247-25")        # True
normalize_key("12.ABC.345/01DE-35")   # ('cnpj', '12ABC34501DE35')
```

## Linha de comando

```bash
copiaecola gerar --chave contato@loja.com.br --nome "Loja da Maria" --cidade "Sao Paulo" --valor 49.90
copiaecola gerar --chave contato@loja.com.br --nome "Loja" --cidade "Recife" --qr pix.png
copiaecola ler "00020126...6304ABCD"
copiaecola ler --json "00020126...6304ABCD"
copiaecola chave "+55 (11) 91234-5678"
```

Exemplo de saída do `ler`:

```text
$ copiaecola ler "00020126410014br.gov.bcb.pix0119contato@loja.com.br520400005303986540549.905802BR5913Loja da Maria6009Sao Paulo62070503***6304B128"
Tipo:      estático
Chave:     contato@loja.com.br
Nome:      Loja da Maria
Cidade:    Sao Paulo
Valor:     49.90
Txid:      (nenhum)
Uso único: não
```

Também funciona sem instalar o comando: `python -m copiaecola ...`.

## Regras que a biblioteca aplica

| Campo | Regra |
|---|---|
| Nome | até 25 caracteres, acentos removidos |
| Cidade | até 15 caracteres, acentos removidos |
| Valor | maior que zero, 2 casas decimais |
| Txid | 1 a 25 letras/números; sem txid vira `***` |
| Telefone | precisa começar com `+55` |

Referência: *Manual de Padrões para Iniciação do Pix* (Banco Central do Brasil).

## Desenvolvimento

```bash
python -m unittest discover -s tests -v
```

Contribuições são bem-vindas! Abra uma issue ou um pull request.

## Licença

[MIT](LICENSE)
