"""Verificação de integridade de arquivos ZIP."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from zipfile import BadZipFile, ZipFile


@dataclass(frozen=True)
class ResultadoVerificacao:
    valido: bool
    mensagem: str
    tamanho_bytes: int = 0


def verificar_zip(caminho: Path) -> ResultadoVerificacao:
    if not caminho.is_file():
        return ResultadoVerificacao(False, "Arquivo ZIP não foi criado.")
    try:
        with ZipFile(caminho) as arquivo_zip:
            arquivo_corrompido = arquivo_zip.testzip()
        if arquivo_corrompido:
            return ResultadoVerificacao(False, f"Arquivo corrompido no ZIP: {arquivo_corrompido}")
    except (BadZipFile, OSError) as erro:
        return ResultadoVerificacao(False, f"ZIP inválido: {erro}")
    return ResultadoVerificacao(True, "ZIP válido.", caminho.stat().st_size)
