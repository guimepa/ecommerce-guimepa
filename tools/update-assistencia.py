#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera assistencia-tecnica-data.js a partir da planilha de garantia.

Fonte:  ../Arquivos Excel/TEXTO GARANTIA POR FORNECEDOR.xlsx
Aba "TEXTO GARANTIA POR FORNECEDOR" -> fabricante, link e texto de garantia.
Aba "TEXTO GERAL" -> orientações gerais (enviadas para todos os itens).

Tratamento aplicado ao extrair (sem alterar a planilha):
- remove o título redundante "Garantia e assistência técnica" do corpo;
- remove linhas de placeholder (ex.: "Fabricante: [Marca do produto]");
- quebra os parágrafos em tópicos (lista de itens).
"""

import json
import os
import sys
import unicodedata

import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_XLSX = os.path.join(
    os.path.dirname(ROOT),
    "Arquivos Excel",
    "TEXTO GARANTIA POR FORNECEDOR.xlsx",
)
OUT_JS = os.path.join(ROOT, "assistencia-tecnica-data.js")

# Nome do fabricante (coluna A) -> arquivo de logo usado pelo portal (logos-marcas/)
FABRICANTE_IMAGE = {
    "TOYAMA": "Toyama.png",
    "MTX": "MTX.png",
    "BOSCH": "Bosch.png",
    "CCM DO BRASIL": "CCM.png",
    "BOVENAU": "BOVENAU.png",
    "BETA": "Beta.png",
    "WORKER": "WORKER.png",
    "BALMER": "Balmer.png",
    "BEL": "Bel.png",
    "MAKITA": "Makita.png",
    "TEKNA": "Tekna.png",
    "BUFFALO": "Buffalo.png",
    "CSM": "CSM.png",
    "PRESTO": "PRESTO.png",
    "CHIAPERINI": "Chiaperini.png",
    "BRANCO": "Branco.png",
    "GMEG": "GMEG.png",
    "LYNUS": "LYNUS.png",
    "WAP": "Wap.png",
    "TRAMONTINA": "Tramontina.png",
    "BRINOX": "Brinox.png",
    "BRITÂNIA": "britania.png",
    "VONDER": "Vonder.png",
}

# Título da aba "TEXTO GERAL" -> título amigável exibido no portal
GERAL_TITULOS = {
    "RECEBIMENTO": "Recebimento do Produto",
}


def norm(s):
    return (
        unicodedata.normalize("NFD", s)
        .encode("ascii", "ignore")
        .decode("ascii")
        .lower()
        .strip()
    )


def _is_placeholder(line):
    n = norm(line)
    return (
        n.startswith("fabricante:")
        or n.startswith("consulte a rede autorizada")
        or n.startswith("formulario de atendimento")
        or n.startswith("link para localizar assistencia")
    )


def split_garantia(text):
    """Quebra o texto de garantia em tópicos (remove título e placeholders)."""
    lines = [l.strip() for l in text.split("\n")]
    lines = [l for l in lines if l]
    if lines and norm(lines[0]).startswith("garantia e assistencia"):
        lines = lines[1:]
    lines = [l for l in lines if l and not _is_placeholder(l)]
    return lines


def split_geral(text):
    """Quebra a orientação geral em tópicos (remove a primeira linha = título)."""
    lines = [l.strip() for l in text.split("\n")]
    lines = [l for l in lines if l]
    if lines:
        lines = lines[1:]
    return [l for l in lines if l]


def main():
    xlsx_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_XLSX
    if not os.path.exists(xlsx_path):
        raise SystemExit("Planilha nao encontrada: %s" % xlsx_path)

    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    if "TEXTO GARANTIA POR FORNECEDOR" not in wb.sheetnames:
        raise SystemExit("Aba 'TEXTO GARANTIA POR FORNECEDOR' nao encontrada.")

    ws = wb["TEXTO GARANTIA POR FORNECEDOR"]
    links = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        fabricante = (row[0] or "").strip() if row[0] else ""
        link = (row[1] or "").strip() if row[1] else ""
        garantia = (row[2] or "").strip() if row[2] else ""
        if not fabricante:
            continue
        image = FABRICANTE_IMAGE.get(fabricante)
        if not image:
            print("AVISO: fabricante sem mapa de logo, ignorado: %r" % fabricante)
            continue
        links[image] = {
            "fabricante": fabricante,
            "link": link,
            "garantia": split_garantia(garantia) if garantia else [],
        }

    geral = {}
    if "TEXTO GERAL" in wb.sheetnames:
        for row in wb["TEXTO GERAL"].iter_rows(min_row=2, values_only=True):
            titulo = (row[0] or "").strip() if row[0] else ""
            texto = (row[1] or "").strip() if row[1] else ""
            if not titulo or not texto:
                continue
            chave = GERAL_TITULOS.get(titulo, titulo)
            topicos = split_geral(texto)
            if topicos:
                geral[chave] = topicos

    lines = []
    lines.append("// Dados de assistência técnica por fornecedor.")
    lines.append("// Chave: nome do arquivo de logo em logos-marcas/ (ex.: 'Vonder.png').")
    lines.append("// Gerado a partir de TEXTO GARANTIA POR FORNECEDOR.xlsx.")
    lines.append("window.assistenciaTecnicaLinks = {")
    for image in sorted(links):
        e = links[image]
        campos = [
            '"fabricante": %s' % json.dumps(e["fabricante"], ensure_ascii=False),
            '"link": %s' % json.dumps(e["link"], ensure_ascii=False),
            '"garantia": %s' % json.dumps(e["garantia"], ensure_ascii=False),
        ]
        lines.append("  %s: { %s }," % (json.dumps(image, ensure_ascii=False), ", ".join(campos)))
    lines.append("};")
    lines.append("window.assistenciaTecnicaGeral = %s;" % json.dumps(geral, ensure_ascii=False, indent=2))

    with open(OUT_JS, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")

    n_topics = sum(len(v["garantia"]) for v in links.values())
    print("Fornecedores gravados: %d | topicos de garantia: %d | orientacoes gerais: %d"
          % (len(links), n_topics, len(geral)))


if __name__ == "__main__":
    main()
