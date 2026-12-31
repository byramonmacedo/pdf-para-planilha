"""Uso: python -m extrator PASTA_DOS_PDFS [--saida PASTA]"""

import argparse
import sys
from pathlib import Path

from .leitura import LayoutInvalido, ler_pdf
from .planilha import gravar
from .validacao import validar


def main(argumentos=None):
    parser = argparse.ArgumentParser(
        prog="extrator", description="Transforma PDFs de notas em planilha."
    )
    parser.add_argument("pasta", type=Path, help="pasta com os PDFs")
    parser.add_argument("--saida", type=Path, default=Path("saida"))
    opcoes = parser.parse_args(argumentos)

    arquivos = sorted(opcoes.pasta.glob("*.pdf"))
    if not arquivos:
        print(f"Nenhum PDF em {opcoes.pasta}", file=sys.stderr)
        return 1

    registros, recusados = [], []
    for arquivo in arquivos:
        try:
            lidos = ler_pdf(arquivo)
        except LayoutInvalido as erro:
            recusados.append(str(erro))
            continue
        registros.extend(lidos)
        print(f"{arquivo.name}: {len(lidos)} lançamentos")

    for erro in recusados:
        print(f"Recusado: {erro}", file=sys.stderr)
    if not registros:
        return 1

    pendencias = validar(registros)
    excel, arquivo_csv = gravar(registros, pendencias, opcoes.saida)
    print(f"Total: {len(registros)} lançamentos, {len(pendencias)} pendências")
    print(f"Gravado: {excel} e {arquivo_csv}")
    return 1 if recusados else 0


if __name__ == "__main__":
    sys.exit(main())
