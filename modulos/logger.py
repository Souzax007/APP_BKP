"""Configuração do log da aplicação."""

from __future__ import annotations

import logging
from pathlib import Path


def configurar_logger(caminho_log: Path) -> logging.Logger:
    logger = logging.getLogger("backup_drive")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    caminho_log.parent.mkdir(parents=True, exist_ok=True)
    destino = str(caminho_log.resolve())
    if not any(isinstance(handler, logging.FileHandler) and handler.baseFilename == destino for handler in logger.handlers):
        handler = logging.FileHandler(caminho_log, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
        logger.addHandler(handler)
    return logger
