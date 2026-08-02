# Backup Drive

Ferramenta Python para compactar pastas em ZIP, validar os arquivos, calcular SHA-256 e manter um histórico em JSON. Não utiliza SQLite nem bibliotecas externas.

## Configuração

O arquivo `config.json` contém caminhos e, opcionalmente, referências a credenciais locais; por isso, ele não é enviado ao Git. Comece criando-o a partir do modelo incluído no projeto:

```bash
cp config.exemplo.json config.json
```

Em seguida, edite `config.json`, principalmente o item em `pastas`, e informe os caminhos que existem no seu computador. Os caminhos relativos (por exemplo, `./backups`) são resolvidos a partir da pasta onde está o `config.json`; também é possível usar caminhos absolutos.

| Atributo | Para que serve |
| --- | --- |
| `pastas` | Lista não vazia de pastas de origem que serão compactadas. Cada item deve ser um caminho em texto; substitua `./minha-pasta-para-backup` pela pasta que deseja salvar. |
| `pasta_temporaria` | Diretório de trabalho temporário usado durante a criação dos backups. |
| `pasta_destino` | Diretório onde os arquivos ZIP gerados serão armazenados. |
| `arquivo_historico` | Caminho do arquivo JSON que registra o resultado de cada execução. |
| `arquivo_log` | Caminho do arquivo de log da aplicação. |
| `nome_pasta_drive` | Nome padrão da pasta que será usada no Google Drive. É usado caso `google_drive.nome_pasta` não seja informado. |
| `google_drive` | Objeto que concentra as configurações do envio opcional para o Google Drive. |
| `google_drive.ativado` | Define se o envio ao Google Drive será feito após a criação do ZIP: `true` ativa e `false` desativa. |
| `google_drive.nome_pasta` | Nome da pasta de destino no Google Drive. A aplicação a cria ou reutiliza quando não houver um ID informado. |
| `google_drive.pasta_id` | ID de uma pasta já existente no Google Drive. Deixe vazio (`""`) para localizar ou criar uma pasta pelo nome. |
| `google_drive.arquivo_credenciais` | Caminho do JSON de credenciais OAuth baixado do Google Cloud Console. |
| `google_drive.arquivo_token` | Caminho do arquivo em que a autorização OAuth obtida será armazenada. |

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
