"""Criação segura de arquivos ZIP."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


class CompactacaoErro(RuntimeError):
    """Falha ao criar o arquivo compactado."""


@dataclass(frozen=True)
class ResultadoCompactacao:
    arquivo: Path
    arquivos: int


def _esta_contido(caminho: Path, diretorio: Path) -> bool:
    try:
        caminho.resolve().relative_to(diretorio.resolve())
        return True
    except ValueError:
        return False


def compactar_pasta(origem: Path, destino: Path, excluidos: tuple[Path, ...] = ()) -> ResultadoCompactacao:
    origem = origem.resolve()
    destino = destino.resolve()
    if not origem.is_dir():
        raise CompactacaoErro(f"A origem não é uma pasta válida: {origem}")
    if _esta_contido(destino, origem):
        raise CompactacaoErro("O arquivo ZIP não pode ser salvo dentro da própria origem.")

    destino.parent.mkdir(parents=True, exist_ok=True)
    quantidade = 0
    try:
        with ZipFile(destino, "w", ZIP_DEFLATED) as arquivo_zip:
            for caminho in sorted(origem.rglob("*")):
                if not caminho.is_file() or caminho.is_symlink():
                    continue
                if any(_esta_contido(caminho, excluido) for excluido in excluidos):
                    continue
                arquivo_zip.write(caminho, caminho.relative_to(origem))
                quantidade += 1
    except OSError as erro:
        raise CompactacaoErro(f"Não foi possível compactar '{origem}': {erro}") from erro
    return ResultadoCompactacao(arquivo=destino, arquivos=quantidade)
