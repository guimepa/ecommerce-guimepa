#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera a BASE ANTERIOR bruta dos prazos de Cross Docking para o Comparativo.

Lê um arquivo crossdocking-prazos-data.js de uma versão anterior (por padrão,
o commit 9454f7e, base de 19/11/2026) e grava crossdocking-prazos-anterior-data.js
com os registros brutos (sem cap de 30 dias e sem agregação fixa).

O portal aplica a MESMA janela de análise (padrão: últimos 90 dias, âncora=dataOc)
tanto à base anterior quanto à base atual, permitindo comparação válida ao mudar
a janela. A base anterior não possui a coluna "Empresa".

Uso:
  python tools/update-comparativo-prazos.py [caminho/para/crossdocking-prazos-data.js]
"""

import datetime
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_JS = os.path.join(ROOT, "crossdocking-prazos-anterior-data.js")
DESCRICAO = "Base anterior (19/11/2026)"
COMMIT_ANTERIOR = "9454f7e"
CAMPOS = ("oc", "nf", "fornecedor", "marca", "logo", "dataOc", "dataNf", "dataEstoque")


def ler_linhas(texto):
    return [json.loads(m) for m in re.findall(r"\{\s*\"oc\":.*?\}", texto, re.S)]


def main():
    origem = sys.argv[1] if len(sys.argv) > 1 else None
    if origem:
        linhas = ler_linhas(open(origem, encoding="utf-8").read())
        origem_desc = os.path.basename(origem)
    else:
        texto = subprocess.check_output(
            ["git", "show", "%s:crossdocking-prazos-data.js" % COMMIT_ANTERIOR],
            cwd=ROOT, stderr=subprocess.STDOUT,
        ).decode("utf-8")
        linhas = ler_linhas(texto)
        origem_desc = "git %s" % COMMIT_ANTERIOR

    registros = [{c: r.get(c, "") for c in CAMPOS} for r in linhas]
    resultado = {
        "descricao": DESCRICAO,
        "origem": origem_desc,
        "geradoEm": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "semEmpresa": True,
        "registros": registros,
    }

    with open(OUT_JS, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("// Base anterior bruta dos prazos de Cross Docking (sem cap de 30 dias).\n")
        fh.write("// Gerado por tools/update-comparativo-prazos.py (não alterar manualmente).\n")
        fh.write("window.crossDockingPrazosAnterior = %s;\n" % json.dumps(resultado, ensure_ascii=False))

    print("Origem: %s" % origem_desc)
    print("Registros brutos exportados: %d" % len(registros))
    print("Gravado: %s" % OUT_JS)


if __name__ == "__main__":
    main()
