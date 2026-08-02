"""Cálculo de hashes de arquivos."""

from __future__ import annotations

import hashlib
from pathlib import Path


def calcular_sha256(caminho: Path, tamanho_bloco: int = 1024 * 1024) -> str:
    """Retorna o SHA-256 sem carregar o arquivo inteiro em memória."""
    digest = hashlib.sha256()
    with caminho.open("rb") as arquivo:
        while bloco := arquivo.read(tamanho_bloco):
            digest.update(bloco)
    return digest.hexdigest()
