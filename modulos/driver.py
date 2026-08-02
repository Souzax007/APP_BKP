"""Destino local e envio opcional para Google Drive."""

from pathlib import Path

from config import ConfiguracaoGoogleDrive


ESCOPO_DRIVE = ["https://www.googleapis.com/auth/drive.file"]


class GoogleDriveErro(RuntimeError):
    """Erro de autenticação ou envio para o Google Drive."""


def preparar_diretorios(pasta_temporaria: Path, pasta_destino: Path) -> None:
    pasta_temporaria.mkdir(parents=True, exist_ok=True)
    pasta_destino.mkdir(parents=True, exist_ok=True)


def _dependencias_google():
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from googleapiclient.discovery import build
        from googleapiclient.http import MediaFileUpload
    except ImportError as erro:
        raise GoogleDriveErro(
            "Dependências do Google Drive ausentes. Execute: "
            "python3 -m pip install -r requirements.txt",
        ) from erro
    return Request, Credentials, InstalledAppFlow, build, MediaFileUpload


def autenticar_google_drive(configuracao: ConfiguracaoGoogleDrive):
    """Abre o navegador na primeira autorização e devolve o cliente Drive v3."""
    Request, Credentials, InstalledAppFlow, build, _ = _dependencias_google()
    credenciais = None
    if configuracao.arquivo_token.is_file():
        credenciais = Credentials.from_authorized_user_file(configuracao.arquivo_token, ESCOPO_DRIVE)
    if credenciais and credenciais.expired and credenciais.refresh_token:
        credenciais.refresh(Request())
    elif not credenciais or not credenciais.valid:
        if not configuracao.arquivo_credenciais.is_file():
            raise GoogleDriveErro(
                f"Arquivo de credenciais OAuth não encontrado: {configuracao.arquivo_credenciais}",
            )
        fluxo = InstalledAppFlow.from_client_secrets_file(configuracao.arquivo_credenciais, ESCOPO_DRIVE)
        credenciais = fluxo.run_local_server(port=0)
    configuracao.arquivo_token.parent.mkdir(parents=True, exist_ok=True)
    configuracao.arquivo_token.write_text(credenciais.to_json(), encoding="utf-8")
    return build("drive", "v3", credentials=credenciais)


def _escapar_consulta(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace("'", "\\'")


def obter_ou_criar_pasta(servico, configuracao: ConfiguracaoGoogleDrive) -> str:
    if configuracao.pasta_id:
        return configuracao.pasta_id
    consulta = (
        "mimeType = 'application/vnd.google-apps.folder' and "
        f"name = '{_escapar_consulta(configuracao.nome_pasta)}' and trashed = false"
    )
    resposta = servico.files().list(q=consulta, spaces="drive", fields="files(id, name)", pageSize=1).execute()
    pastas = resposta.get("files", [])
    if pastas:
        return pastas[0]["id"]
    pasta = servico.files().create(
        body={"name": configuracao.nome_pasta, "mimeType": "application/vnd.google-apps.folder"},
        fields="id",
    ).execute()
    return pasta["id"]


def enviar_para_google_drive(caminho: Path, configuracao: ConfiguracaoGoogleDrive) -> dict[str, str]:
    """Envia um ZIP validado e devolve seus metadados no Drive."""
    if not caminho.is_file():
        raise GoogleDriveErro(f"Arquivo para envio não encontrado: {caminho}")
    _, _, _, _, MediaFileUpload = _dependencias_google()
    servico = autenticar_google_drive(configuracao)
    pasta_id = obter_ou_criar_pasta(servico, configuracao)
    resposta = servico.files().create(
        body={"name": caminho.name, "parents": [pasta_id]},
        media_body=MediaFileUpload(str(caminho), mimetype="application/zip", resumable=True),
        fields="id, name, webViewLink",
    ).execute()
    return {
        "id": resposta["id"],
        "nome": resposta["name"],
        "link": resposta.get("webViewLink", ""),
        "pasta_id": pasta_id,
    }
