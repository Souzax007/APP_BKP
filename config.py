"""Leitura e validação da configuração do projeto."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path


class ConfiguracaoErro(ValueError):
    """Erro em um arquivo de configuração."""


@dataclass(frozen=True)
class Configuracao:
    pastas: tuple[Path, ...]
    pasta_temporaria: Path
    pasta_destino: Path
    arquivo_historico: Path
    arquivo_log: Path
    nome_pasta_drive: str
    google_drive: "ConfiguracaoGoogleDrive"


@dataclass(frozen=True)
class ConfiguracaoGoogleDrive:
    ativado: bool
    nome_pasta: str
    pasta_id: str | None
    arquivo_credenciais: Path
    arquivo_token: Path


def _resolver(caminho: str, base: Path) -> Path:
    candidato = Path(caminho).expanduser()
    return (base / candidato).resolve() if not candidato.is_absolute() else candidato.resolve()


def carregar_configuracao(caminho_config: Path) -> Configuracao:
    caminho_config = caminho_config.expanduser().resolve()
    if not caminho_config.is_file():
        raise ConfiguracaoErro(f"arquivo não encontrado: {caminho_config}")

    try:
        dados = json.loads(caminho_config.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        raise ConfiguracaoErro(f"JSON inválido: {erro.msg} (linha {erro.lineno})") from erro

    if not isinstance(dados, dict):
        raise ConfiguracaoErro("a raiz do JSON deve ser um objeto")
    pastas = dados.get("pastas")
    if not isinstance(pastas, list) or not pastas or not all(isinstance(item, str) and item.strip() for item in pastas):
        raise ConfiguracaoErro("'pastas' deve ser uma lista não vazia de caminhos")

    base = caminho_config.parent
    def texto(chave: str, padrao: str) -> str:
        valor = dados.get(chave, padrao)
        if not isinstance(valor, str) or not valor.strip():
            raise ConfiguracaoErro(f"'{chave}' deve ser um texto não vazio")
        return valor

    nome_pasta_drive = texto("nome_pasta_drive", "Backups")
    dados_drive = dados.get("google_drive", {})
    if not isinstance(dados_drive, dict):
        raise ConfiguracaoErro("'google_drive' deve ser um objeto")
    ativado = dados_drive.get("ativado", False)
    if not isinstance(ativado, bool):
        raise ConfiguracaoErro("'google_drive.ativado' deve ser verdadeiro ou falso")
    pasta_id = dados_drive.get("pasta_id") or None
    if pasta_id is not None and not isinstance(pasta_id, str):
        raise ConfiguracaoErro("'google_drive.pasta_id' deve ser texto")

    return Configuracao(
        pastas=tuple(_resolver(item, base) for item in pastas),
        pasta_temporaria=_resolver(texto("pasta_temporaria", "./temporario"), base),
        pasta_destino=_resolver(texto("pasta_destino", "./backups"), base),
        arquivo_historico=_resolver(texto("arquivo_historico", "./historico_backups.json"), base),
        arquivo_log=_resolver(texto("arquivo_log", "./logs/backup.log"), base),
        nome_pasta_drive=nome_pasta_drive,
        google_drive=ConfiguracaoGoogleDrive(
            ativado=ativado,
            nome_pasta=texto_drive(dados_drive, "nome_pasta", nome_pasta_drive),
            pasta_id=pasta_id,
            arquivo_credenciais=_resolver(texto_drive(dados_drive, "arquivo_credenciais", "./credentials.json"), base),
            arquivo_token=_resolver(texto_drive(dados_drive, "arquivo_token", "./token.json"), base),
        ),
    )


def texto_drive(dados_drive: dict, chave: str, padrao: str) -> str:
    valor = dados_drive.get(chave, padrao)
    if not isinstance(valor, str) or not valor.strip():
        raise ConfiguracaoErro(f"'google_drive.{chave}' deve ser um texto não vazio")
    return valor
