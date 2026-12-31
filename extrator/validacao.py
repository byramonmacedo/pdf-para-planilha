"""Aponta o que precisa de conferência humana, sem corrigir nada sozinho."""

from collections import Counter
from dataclasses import dataclass

from .leitura import Registro


@dataclass(frozen=True)
class Pendencia:
    registro: Registro
    motivo: str


def chave(registro):
    return (
        registro.escola,
        registro.turma,
        registro.bimestre,
        registro.aluno.casefold(),
        registro.disciplina.casefold(),
    )


def validar(registros):
    repetidos = Counter(chave(r) for r in registros)
    pendencias = []

    for r in registros:
        if not r.aluno:
            pendencias.append(Pendencia(r, "Aluno sem nome"))
        if r.nota is None:
            pendencias.append(Pendencia(r, "Nota ausente ou ilegível"))
        elif not 0 <= r.nota <= 10:
            pendencias.append(Pendencia(r, "Nota fora de 0 a 10"))
        if r.faltas is None:
            pendencias.append(Pendencia(r, "Faltas ausentes ou ilegíveis"))
        elif r.faltas < 0:
            pendencias.append(Pendencia(r, "Faltas negativas"))
        if repetidos[chave(r)] > 1:
            pendencias.append(Pendencia(r, "Lançamento repetido"))

    return pendencias
