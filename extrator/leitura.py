"""Lê os PDFs e devolve uma linha por aluno e disciplina."""

import re
from dataclasses import dataclass
from pathlib import Path

import pdfplumber

CABECALHO = re.compile(
    r"Escola:\s*(?P<escola>.+?)\s+Turma:\s*(?P<turma>.+?)\s+Bimestre:\s*(?P<bimestre>\d)"
)
COLUNAS = ["Nº", "Aluno", "Disciplina", "Nota", "Faltas"]


@dataclass(frozen=True)
class Registro:
    arquivo: str
    pagina: int
    escola: str
    turma: str
    bimestre: int
    numero: int | None
    aluno: str
    disciplina: str
    nota: float | None
    faltas: int | None


class LayoutInvalido(ValueError):
    """O PDF não tem o cabeçalho ou a tabela esperada."""


def ler_numero(texto):
    """Converte '7,5' em 7.5. Devolve None se estiver vazio ou não for número."""
    texto = (texto or "").strip().replace(",", ".")
    try:
        return float(texto)
    except ValueError:
        return None


def ler_inteiro(texto):
    numero = ler_numero(texto)
    if numero is None or not numero.is_integer():
        return None
    return int(numero)


def limpar(texto):
    """Junta quebras de linha e espaços repetidos dentro da célula."""
    return " ".join((texto or "").split())


def ler_pdf(caminho):
    """Lê todas as páginas de um PDF."""
    caminho = Path(caminho)
    registros = []
    cabecalho = None

    with pdfplumber.open(caminho) as pdf:
        for numero_pagina, pagina in enumerate(pdf.pages, start=1):
            encontrado = CABECALHO.search(pagina.extract_text() or "")
            # Páginas de continuação podem vir sem cabeçalho: vale o anterior.
            cabecalho = encontrado or cabecalho
            if cabecalho is None:
                raise LayoutInvalido(f"{caminho.name}: cabeçalho não encontrado")

            for tabela in pagina.extract_tables():
                for linha in tabela:
                    celulas = [limpar(c) for c in linha]
                    if len(celulas) != len(COLUNAS) or celulas == COLUNAS:
                        continue
                    numero, aluno, disciplina, nota, faltas = celulas
                    registros.append(
                        Registro(
                            arquivo=caminho.name,
                            pagina=numero_pagina,
                            escola=cabecalho["escola"],
                            turma=cabecalho["turma"],
                            bimestre=int(cabecalho["bimestre"]),
                            numero=ler_inteiro(numero),
                            aluno=aluno,
                            disciplina=disciplina,
                            nota=ler_numero(nota),
                            faltas=ler_inteiro(faltas),
                        )
                    )

    if not registros:
        raise LayoutInvalido(f"{caminho.name}: nenhuma tabela de notas encontrada")
    return registros
