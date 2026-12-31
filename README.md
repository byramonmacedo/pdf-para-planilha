# PDF para planilha

[![Testes](https://github.com/byramonmacedo/pdf-para-planilha/actions/workflows/testes.yml/badge.svg)](https://github.com/byramonmacedo/pdf-para-planilha/actions/workflows/testes.yml)

Lê mapas de notas em PDF, confere os lançamentos e entrega uma planilha pronta para análise, sem digitação.

![PDF de notas à esquerda e, à direita, a aba do Excel com os erros encontrados](docs/antes-e-depois.png)

Projeto de demonstração. Escolas, alunos e notas são inventados.

## O problema

Relatórios escolares costumam sair do sistema em PDF, um por turma. Para comparar turmas ou montar um painel, alguém copia tudo à mão, e um erro de digitação passa sem ninguém ver.

## O que ele faz

1. Lê todos os PDFs de uma pasta, inclusive tabelas que continuam na página seguinte.
2. Converte notas com vírgula em números.
3. Separa o que precisa de conferência: nota vazia, nota fora de 0 a 10, falta ilegível e lançamento repetido.
4. Grava `notas.xlsx`, com as abas **Dados**, **Resumo** e **Pendências**, e `notas.csv`, para importar no Power BI.

O programa aponta o erro, mas não corrige sozinho. Cada linha guarda o arquivo e a página de origem, e os lançamentos pendentes ficam fora das médias do resumo.

## Como usar

Requer Python 3.10 ou mais novo.

```bash
git clone https://github.com/byramonmacedo/pdf-para-planilha.git
cd pdf-para-planilha
pip install -r requirements.txt
python -m extrator exemplos/pdfs
```

Resultado com os três PDFs de exemplo:

```text
turma_1.pdf: 48 lançamentos
turma_2.pdf: 49 lançamentos
turma_3.pdf: 48 lançamentos
Total: 145 lançamentos, 4 pendências
Gravado: saida/notas.xlsx e saida/notas.csv
```

Os erros da `turma_2.pdf` foram colocados de propósito.

## Organização

| Caminho | Função |
| :--- | :--- |
| `extrator/leitura.py` | Lê o PDF com pdfplumber |
| `extrator/validacao.py` | Aplica as regras de conferência |
| `extrator/planilha.py` | Grava o Excel com openpyxl e o CSV |
| `exemplos/gerar_pdfs.py` | Gera os PDFs fictícios |
| `tests/` | Testes, executados a cada envio pelo GitHub Actions |

Para rodar os testes:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Limites

- Funciona com PDFs que têm texto. Documentos escaneados precisariam de OCR.
- Espera o cabeçalho e as cinco colunas do exemplo. PDFs sem esse formato são recusados com aviso.

## Autor

Ramon Macedo · [Portfólio](https://byramonmacedo.github.io) · [LinkedIn](https://www.linkedin.com/in/ramon-eduardo-macedo/)
