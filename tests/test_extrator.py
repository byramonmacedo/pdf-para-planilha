import csv
from dataclasses import replace

import pytest
from openpyxl import load_workbook
from reportlab.pdfgen import canvas

from exemplos.gerar_pdfs import gerar
from extrator.__main__ import main
from extrator.leitura import LayoutInvalido, ler_inteiro, ler_numero, ler_pdf
from extrator.planilha import resumir
from extrator.validacao import validar


@pytest.fixture(scope="module")
def pdfs(tmp_path_factory):
    pasta = tmp_path_factory.mktemp("pdfs")
    gerar(pasta)
    return pasta


@pytest.mark.parametrize(
    "texto, esperado", [("7,5", 7.5), ("10", 10.0), ("", None), ("-", None), (None, None)]
)
def test_numero_em_portugues(texto, esperado):
    assert ler_numero(texto) == esperado


def test_falta_quebrada_nao_vira_inteiro():
    assert ler_inteiro("2,5") is None


def test_le_todas_as_paginas_e_o_cabecalho(pdfs):
    registros = ler_pdf(pdfs / "turma_1.pdf")
    assert len(registros) == 48
    assert {r.pagina for r in registros} == {1, 2}
    assert {(r.escola, r.turma, r.bimestre) for r in registros} == {
        ("EMEF Vale das Estrelas", "6º A", 1)
    }


def test_pdf_correto_nao_tem_pendencia(pdfs):
    assert validar(ler_pdf(pdfs / "turma_1.pdf")) == []


def test_aponta_os_erros_do_exemplo(pdfs):
    motivos = sorted(p.motivo for p in validar(ler_pdf(pdfs / "turma_2.pdf")))
    assert motivos == [
        "Lançamento repetido",
        "Lançamento repetido",
        "Nota ausente ou ilegível",
        "Nota fora de 0 a 10",
    ]


def test_resumo_ignora_pendencias(pdfs):
    base = ler_pdf(pdfs / "turma_1.pdf")[0]
    certo = replace(base, nota=8.0, faltas=2)
    errado = replace(base, aluno="Outro", nota=None)
    assert resumir([certo, errado], {errado})[0][-3:] == [1, 8.0, 2]


def test_pdf_com_outro_layout_e_recusado(tmp_path):
    arquivo = tmp_path / "outro.pdf"
    pagina = canvas.Canvas(str(arquivo))
    pagina.drawString(100, 700, "Outro documento")
    pagina.save()
    with pytest.raises(LayoutInvalido):
        ler_pdf(arquivo)


def test_fluxo_completo(pdfs, tmp_path):
    assert main([str(pdfs), "--saida", str(tmp_path)]) == 0
    livro = load_workbook(tmp_path / "notas.xlsx")
    assert livro.sheetnames == ["Dados", "Resumo", "Pendências"]
    assert livro["Dados"].max_row == 146
    assert livro["Resumo"].max_row == 13
    assert livro["Pendências"].max_row == 5
    with (tmp_path / "notas.csv").open(encoding="utf-8-sig") as arquivo:
        assert len(list(csv.reader(arquivo, delimiter=";"))) == 146


def test_pasta_vazia_avisa(tmp_path):
    assert main([str(tmp_path)]) == 1
