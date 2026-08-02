"""Persistência atômica do histórico em JSON."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
from typing import Any


class HistoricoErro(ValueError):
    """Histórico JSON ausente ou inválido."""


def carregar_historico(caminho: Path) -> list[dict[str, Any]]:
    if not caminho.exists():
        return []
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as erro:
        raise HistoricoErro(f"não foi possível ler {caminho}: {erro}") from erro
    if not isinstance(dados, list) or not all(isinstance(item, dict) for item in dados):
        raise HistoricoErro("o histórico deve ser uma lista JSON de objetos")
    return dados


def salvar_historico(caminho: Path, registros: list[dict[str, Any]]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=caminho.parent, delete=False) as temporario:
        json.dump(registros, temporario, ensure_ascii=False, indent=2)
        temporario.write("\n")
        nome_temporario = temporario.name
    Path(nome_temporario).replace(caminho)


def adicionar_registro(caminho: Path, registro: dict[str, Any]) -> None:
    registros = carregar_historico(caminho)
    registros.append(registro)
    salvar_historico(caminho, registros)
