"""Grava o Excel (dados, resumo e pendências) e um CSV pronto para o Power BI."""

import csv
from collections import defaultdict
from dataclasses import asdict, fields
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from .leitura import Registro

TITULOS = {
    "arquivo": "Arquivo",
    "pagina": "Página",
    "escola": "Escola",
    "turma": "Turma",
    "bimestre": "Bimestre",
    "numero": "Nº",
    "aluno": "Aluno",
    "disciplina": "Disciplina",
    "nota": "Nota",
    "faltas": "Faltas",
}
CAMPOS = [c.name for c in fields(Registro)]


def resumir(registros, com_pendencia=frozenset()):
    """Média e faltas por turma e disciplina, sem os lançamentos pendentes."""
    grupos = defaultdict(list)
    for r in registros:
        if r not in com_pendencia:
            grupos[(r.escola, r.turma, r.bimestre, r.disciplina)].append(r)

    return [
        [
            *grupo,
            len(itens),
            round(sum(r.nota for r in itens) / len(itens), 2),
            sum(r.faltas for r in itens),
        ]
        for grupo, itens in sorted(grupos.items())
    ]


def preencher(aba, titulos, linhas):
    aba.append(titulos)
    for linha in linhas:
        aba.append(linha)

    for celula in aba[1]:
        celula.font = Font(bold=True, color="FFFFFF")
        celula.fill = PatternFill("solid", fgColor="1F3A5F")
    for indice, coluna in enumerate(aba.columns, start=1):
        maior = max(len(str(c.value)) for c in coluna if c.value is not None)
        aba.column_dimensions[get_column_letter(indice)].width = min(maior + 3, 45)
    aba.freeze_panes = "A2"
    aba.auto_filter.ref = aba.dimensions


def gravar(registros, pendencias, pasta):
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    titulos = [TITULOS[c] for c in CAMPOS]
    linhas = [list(asdict(r).values()) for r in registros]

    livro = Workbook()
    aba = livro.active
    aba.title = "Dados"
    preencher(aba, titulos, linhas)
    preencher(
        livro.create_sheet("Resumo"),
        ["Escola", "Turma", "Bimestre", "Disciplina", "Alunos", "Média", "Faltas"],
        resumir(registros, {p.registro for p in pendencias}),
    )
    preencher(
        livro.create_sheet("Pendências"),
        ["Motivo", *titulos],
        [[p.motivo, *asdict(p.registro).values()] for p in pendencias],
    )
    excel = pasta / "notas.xlsx"
    livro.save(excel)

    # utf-8-sig e ponto e vírgula: abre certo no Excel em português.
    arquivo_csv = pasta / "notas.csv"
    with arquivo_csv.open("w", newline="", encoding="utf-8-sig") as saida:
        escritor = csv.writer(saida, delimiter=";")
        escritor.writerow(titulos)
        for linha in linhas:
            escritor.writerow(
                [str(v).replace(".", ",") if isinstance(v, float) else v for v in linha]
            )

    return excel, arquivo_csv
