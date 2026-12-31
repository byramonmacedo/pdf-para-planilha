"""Gera PDFs de exemplo. Escolas, alunos e notas são inventados."""

import random
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.platypus import Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

ALUNOS = [
    "Aluno Exemplo " + nome
    for nome in ("Azul", "Bege", "Cinza", "Dourado", "Esmeralda", "Fúcsia",
                 "Grená", "Índigo", "Jade", "Lilás", "Marrom", "Natural")
]
DISCIPLINAS = ["Língua Portuguesa", "Matemática", "Ciências", "História"]
TURMAS = [
    ("EMEF Vale das Estrelas", "6º A", 1),
    ("EMEF Vale das Estrelas", "7º B", 1),
    ("EMEF Monte Claro", "6º A", 1),
]


def gerar(pasta):
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    sorteio = random.Random(2026)  # mesma semente, mesmos PDFs
    estilos = getSampleStyleSheet()

    for indice, (escola, turma, bimestre) in enumerate(TURMAS, start=1):
        linhas = [["Nº", "Aluno", "Disciplina", "Nota", "Faltas"]]
        for numero, aluno in enumerate(ALUNOS, start=1):
            for disciplina in DISCIPLINAS:
                nota = sorteio.randint(6, 20) / 2
                linhas.append([
                    str(numero), aluno, disciplina,
                    f"{nota:.1f}".replace(".", ","), str(sorteio.randint(0, 6)),
                ])

        if indice == 2:  # erros de propósito, para aparecerem em Pendências
            linhas[3][3] = ""
            linhas[10][3] = "11,0"
            linhas.append(list(linhas[5]))

        tabela = Table(linhas, repeatRows=1, colWidths=[30, 170, 130, 50, 50])
        tabela.setStyle(TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE6F1")),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
        ]))
        cabecalho = f"Escola: {escola} Turma: {turma} Bimestre: {bimestre}"
        SimpleDocTemplate(
            str(pasta / f"turma_{indice}.pdf"), pagesize=A4, invariant=1,
            title="Mapa de notas (exemplo fictício)",
        ).build([
            Paragraph("Mapa de notas (dados fictícios)", estilos["Title"]),
            Paragraph(cabecalho, estilos["Normal"]),
            Spacer(1, 12),
            tabela,
        ])


if __name__ == "__main__":
    gerar(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "pdfs")
