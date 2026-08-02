"""Ponto de entrada da ferramenta de backup."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

from config import ConfiguracaoErro, carregar_configuracao
from modulos.backup import executar_backup
from modulos.driver import GoogleDriveErro, autenticar_google_drive
from modulos.historico import HistoricoErro, carregar_historico


def criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Cria backups ZIP e registra o resultado em JSON.",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(__file__).with_name("config.json"),
        help="Caminho do arquivo de configuração JSON.",
    )
    parser.add_argument(
        "--autorizar-drive",
        action="store_true",
        help="Abre o navegador para autorizar o acesso ao Google Drive, sem criar backup.",
    )
    parser.add_argument(
        "--listar",
        action="store_true",
        help="Mostra o histórico de backups e não executa um novo backup.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Valida a configuração e as origens sem criar arquivos.",
    )
    return parser


def mostrar_historico(caminho: Path) -> int:
    try:
        registros = carregar_historico(caminho)
    except HistoricoErro as erro:
        print(f"Erro ao ler o histórico: {erro}", file=sys.stderr)
        return 1

    if not registros:
        print("Nenhum backup registrado.")
        return 0

    for registro in registros:
        print(
            f"{registro['data']} | {registro['status'].upper():7} | "
            f"{registro['origem']} | {registro.get('arquivo', '-')}",
        )
        if registro.get("erro"):
            print(f"  Erro: {registro['erro']}")
    return 0


def main() -> int:
    args = criar_parser().parse_args()
    try:
        configuracao = carregar_configuracao(args.config)
    except ConfiguracaoErro as erro:
        print(f"Configuração inválida: {erro}", file=sys.stderr)
        return 2

    if args.listar:
        return mostrar_historico(configuracao.arquivo_historico)
    if args.autorizar_drive:
        if not configuracao.google_drive.ativado:
            print("Ative 'google_drive.ativado' no config.json antes de autorizar.", file=sys.stderr)
            return 2
        try:
            autenticar_google_drive(configuracao.google_drive)
        except GoogleDriveErro as erro:
            print(f"Não foi possível autorizar o Google Drive: {erro}", file=sys.stderr)
            return 1
        print("Google Drive autorizado com sucesso.")
        return 0

    resumo = executar_backup(configuracao, dry_run=args.dry_run)
    print(resumo.mensagem())
    return 0 if resumo.falhas == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
