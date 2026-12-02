# Changelog

Todas as mudanças relevantes deste projeto ficam registradas aqui.
O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/)
e o projeto usa [versionamento semântico](https://semver.org/lang/pt-BR/).

## [Não lançado]

### Adicionado

- Arquivo `py.typed`: editores e verificadores de tipo (mypy, Pyright) passam a usar as anotações da biblioteca.
- README: badges de versão no PyPI e versões do Python, exemplo de saída do `copiaecola ler`.
- Metadados do PyPI: versões do Python suportadas, status do projeto e link para o changelog.

## [0.2.0] - 2026-11-30

### Adicionado

- `parse_payload` agora lê **PIX dinâmico** (campo 26 com URL no subcampo 25), em vez de dar erro. O resultado traz `url` e a propriedade `is_dynamic`.
- `PixInfo.to_dict()`: devolve os dados em formato simples, prontos para JSON.
- `copiaecola ler --json`: mostra o resultado em JSON, para usar em outros programas.
- `copiaecola ler` agora mostra se o PIX é estático ou dinâmico.

### Alterado

- `PixInfo.key` pode ser `None` (no PIX dinâmico não há chave no código).

## [0.1.0] - 2026-11-30

Primeira versão.

### Adicionado

- `build_payload`: gera o PIX copia e cola estático (chave, nome, cidade, valor, txid, descrição e uso único).
- `parse_payload` e `is_valid_payload`: leem um código copia e cola e conferem o CRC16.
- `normalize_key`, `key_type` e `is_valid_key`: validam chaves PIX (CPF, CNPJ, e-mail, telefone +55 e chave aleatória), incluindo o novo CNPJ alfanumérico.
- Comando de terminal `copiaecola` com `gerar`, `ler` e `chave`.
- Geração opcional de QR Code com `pip install "copiaecola[qr]"`.

[0.2.0]: https://github.com/clauwebmartins/copiaecola/releases/tag/v0.2.0
[0.1.0]: https://github.com/clauwebmartins/copiaecola/releases/tag/v0.1.0
