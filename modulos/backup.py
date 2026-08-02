"""Orquestração do processo de backup."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import logging
from pathlib import Path

from config import Configuracao
from .compactar import CompactacaoErro, compactar_pasta
from .driver import enviar_para_google_drive, preparar_diretorios
from .hash import calcular_sha256
from .historico import adicionar_registro
from .logger import configurar_logger
from .verificar import verificar_zip


@dataclass
class ResumoBackup:
    sucesso: int = 0
    falhas: int = 0
    ignoradas: int = 0
    simuladas: int = 0

    def mensagem(self) -> str:
        return (
            f"Backup finalizado: {self.sucesso} sucesso(s), {self.falhas} falha(s), "
            f"{self.ignoradas} origem(ns) ignorada(s), {self.simuladas} simulação(ões)."
        )


def _agora() -> datetime:
    return datetime.now(timezone.utc)


def _nome_zip(origem: Path, instante: datetime) -> str:
    nome_seguro = "".join(caractere if caractere.isalnum() or caractere in "-_" else "_" for caractere in origem.name)
    return f"{nome_seguro}_{instante.strftime('%Y%m%dT%H%M%SZ')}.zip"


def _registrar(configuracao: Configuracao, registro: dict, logger: logging.Logger) -> None:
    try:
        adicionar_registro(configuracao.arquivo_historico, registro)
    except Exception:
        logger.exception("Não foi possível atualizar o histórico JSON")


def executar_backup(configuracao: Configuracao, dry_run: bool = False) -> ResumoBackup:
    """Executa o backup de cada origem válida e registra todos os resultados."""
    if dry_run:
        logger = logging.getLogger("backup_drive.dry_run")
        logger.addHandler(logging.NullHandler())
    else:
        logger = configurar_logger(configuracao.arquivo_log)
    resumo = ResumoBackup()
    if not dry_run:
        preparar_diretorios(configuracao.pasta_temporaria, configuracao.pasta_destino)

    for origem in configuracao.pastas:
        instante = _agora()
        registro = {
            "data": instante.isoformat(),
            "origem": str(origem),
            "destino": str(configuracao.pasta_destino),
            "status": "falha",
        }
        if not origem.is_dir():
            registro["erro"] = "Pasta de origem não encontrada ou não é um diretório."
            logger.warning("Origem ignorada: %s", origem)
            if not dry_run:
                _registrar(configuracao, registro, logger)
            resumo.ignoradas += 1
            continue

        nome_arquivo = _nome_zip(origem, instante)
        destino = configuracao.pasta_destino / nome_arquivo
        if dry_run:
            logger.info("Simulação validada para %s", origem)
            resumo.simuladas += 1
            continue

        try:
            resultado = compactar_pasta(origem, destino, excluidos=(configuracao.pasta_destino, configuracao.pasta_temporaria))
            verificacao = verificar_zip(destino)
            if not verificacao.valido:
                raise CompactacaoErro(verificacao.mensagem)
            registro.update({
                "status": "sucesso",
                "arquivo": str(destino),
                "arquivos": resultado.arquivos,
                "tamanho_bytes": verificacao.tamanho_bytes,
                "sha256": calcular_sha256(destino),
            })
            if configuracao.google_drive.ativado:
                registro["google_drive"] = enviar_para_google_drive(destino, configuracao.google_drive)
            logger.info("Backup concluído: %s -> %s", origem, destino)
            resumo.sucesso += 1
        except Exception as erro:
            registro["erro"] = str(erro)
            logger.exception("Falha no backup de %s", origem)
            resumo.falhas += 1
        finally:
            if not dry_run:
                _registrar(configuracao, registro, logger)
    return resumo
