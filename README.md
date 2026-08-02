# Backup Drive

Ferramenta Python para compactar pastas em ZIP, validar os arquivos, calcular SHA-256 e manter um histórico em JSON. Não utiliza SQLite nem bibliotecas externas.

## Configuração

Edite `config.json` antes de executar:

- `pastas`: lista de diretórios que serão incluídos no backup;
- `pasta_destino`: onde os ZIPs serão salvos;
- `arquivo_historico`: arquivo JSON com os resultados;
- `arquivo_log`: arquivo de log;
- `pasta_temporaria`: diretório de trabalho criado pela aplicação.

Em Linux, o nome do caminho diferencia maiúsculas e minúsculas. Adicione apenas origens que realmente existam no seu computador.

## Uso

```bash
python3 main.py --dry-run
python3 main.py
python3 main.py --listar
```

`--dry-run` valida as origens sem criar ZIPs. A execução normal cria um ZIP por origem válida no destino configurado. Cada resultado, inclusive origem ausente ou falha, é salvo em `historico_backups.json`.

## Histórico JSON

Cada registro contém data em UTC, origem, destino, status, arquivo ZIP, quantidade de arquivos, tamanho, SHA-256 e uma mensagem de erro quando aplicável. A escrita é atômica para reduzir o risco de corromper o histórico.

## Enviar os ZIPs para o Google Drive

O envio é opcional e só acontece após o ZIP ser criado, validado e ter o SHA-256 calculado. Quando ativado, cada ZIP também é enviado para a pasta configurada no seu Google Drive; o histórico JSON recebe o ID e o link do arquivo remoto.

1. No [Google Cloud Console](https://console.cloud.google.com/), crie ou selecione um projeto e ative a **Google Drive API**.
2. Configure a tela de consentimento OAuth e crie um cliente OAuth do tipo **Aplicativo para computador**.
3. Baixe o JSON da credencial e salve-o na raiz do projeto como `credentials.json`. Esse arquivo e o futuro `token.json` já estão no `.gitignore` e não devem ser enviados ao Git.
4. Instale as dependências:

```bash
python3 -m pip install -r requirements.txt
```

5. Em `config.json`, troque `"ativado": false` por `"ativado": true`. Você pode alterar `nome_pasta`; a aplicação cria ou reutiliza essa pasta no Drive. Caso já saiba o ID de uma pasta de destino, preencha `pasta_id` para usá-la diretamente.
6. Autorize uma vez, no navegador:

```bash
python3 main.py --autorizar-drive
```

7. Execute o backup normalmente:

```bash
python3 main.py
```

A primeira autorização abre o navegador; depois o `token.json` permite renovar o acesso sem nova autorização. O projeto solicita o escopo `drive.file`, limitado aos arquivos que este aplicativo cria. A documentação oficial do Google descreve a criação do cliente OAuth para desktop e o armazenamento do token, além do upload de arquivos pela Drive API.

## Testes

```bash
python3 -m unittest discover -s tests -v
```
