#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera o resumo da VERSÃO ANTERIOR dos prazos de Cross Docking.

Lê um arquivo crossdocking-prazos-data.js de uma versão anterior e grava
crossdocking-prazos-anterior-data.js com as médias consolidadas (geral e por
marca). A versão atual é calculada em tempo real pelo portal, a partir do
crossdocking-prazos-data.js em uso.

Uso:
  python tools/update-comparativo-prazos.py [caminho/para/crossdocking-prazos-data.js]

Sem argumento, usa o arquivo do último commit (git HEAD), que é a versão
anterior enquanto a atualização atual não tiver sido commitada.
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
DESCRICAO = "Base anterior (até 19/11/2026)"
TOTAL_CAP = 30


def ler_linhas(caminho):
    texto = open(caminho, encoding="utf-8").read()
    return [json.loads(m) for m in re.findall(r"\{\s*\"oc\":.*?\}", texto)]


def dias_uteis(inicio, fim):
    """Dias úteis em (inicio, fim], mesmo critério do portal."""
    a = datetime.date.fromisoformat(inicio)
    b = datetime.date.fromisoformat(fim)
    d, n = a + datetime.timedelta(days=1), 0
    while d <= b:
        if d.weekday() < 5:
            n += 1
        d += datetime.timedelta(days=1)
    return n


def medias(linhas):
    geral = []
    por_marca = {}
    for r in linhas:
        if not (r.get("dataOc") and r.get("dataNf") and r.get("dataEstoque")):
            continue
        a = dias_uteis(r["dataOc"], r["dataNf"])
        b = dias_uteis(r["dataNf"], r["dataEstoque"])
        t = dias_uteis(r["dataOc"], r["dataEstoque"])
        if a < 0 or b < 0 or t > TOTAL_CAP:
            continue
        geral.append((a, b, t))
        chave = r.get("marca") or r.get("logo") or r.get("fornecedor") or "—"
        g = por_marca.setdefault(chave, {"n": 0, "soma": 0.0, "fornecedor": r.get("fornecedor", ""), "logo": r.get("logo", "")})
        g["n"] += 1
        g["soma"] += t

    def pack(vals):
        n = len(vals)
        return {
            "n": n,
            "media": round(sum(v[2] for v in vals) / n, 2) if n else None,
            "mediaOc": round(sum(v[0] for v in vals) / n, 2) if n else None,
            "mediaNf": round(sum(v[1] for v in vals) / n, 2) if n else None,
        }

    marcas = {}
    for chave, g in sorted(por_marca.items()):
        marcas[chave] = {
            "n": g["n"],
            "media": round(g["soma"] / g["n"], 2),
            "fornecedor": g["fornecedor"],
            "logo": g["logo"],
        }
    return {"geral": pack(geral), "marcas": marcas}


def main():
    origem = sys.argv[1] if len(sys.argv) > 1 else None
    tmp = os.path.join(tempfile.gettempdir(), "crossdocking-prazos-anterior-tmp.js")
    if origem:
        linhas = ler_linhas(origem)
        origem_desc = os.path.basename(origem)
    else:
        dados = subprocess.check_output(
            ["git", "show", "HEAD:crossdocking-prazos-data.js"],
            cwd=ROOT, stderr=subprocess.STDOUT,
        ).decode("utf-8")
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(dados)
        linhas = ler_linhas(tmp)
        os.remove(tmp)
        origem_desc = "git HEAD (último commit)"

    resumo = medias(linhas)
    resultado = {
        "descricao": DESCRICAO,
        "origem": origem_desc,
        "geradoEm": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "geral": resumo["geral"],
        "marcas": resumo["marcas"],
    }

    with open(OUT_JS, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("// Resumo da versão anterior dos prazos de Cross Docking.\n")
        fh.write("// Gerado por tools/update-comparativo-prazos.py (não alterar manualmente).\n")
        fh.write("window.crossDockingPrazosAnterior = %s;\n" % json.dumps(resultado, ensure_ascii=False, indent=2))

    print("Origem: %s" % origem_desc)
    print("Registros com ciclo completo: %d" % resumo["geral"]["n"])
    print("Prazo médio anterior: %s dias úteis" % resumo["geral"]["media"])
    print("Marcas consolidadas: %d" % len(resumo["marcas"]))
    print("Gravado: %s" % OUT_JS)


if __name__ == "__main__":
    main()
