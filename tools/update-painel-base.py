#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Atualiza acoes-data.js e marketplaces-data.js a partir da planilha-base do Google Sheets.

Fonte (exportada em CSV, mesma aba do painel):
  BASE GOOGLE SHEETS/Ações.csv             -> aba "Ações"        -> acoes-data.js
  BASE GOOGLE SHEETS/MARKETPLACES V2.csv   -> aba "MARKETPLACES V2" -> marketplaces-data.js

Para atualizar: exporte novamente as abas do Google Sheets em CSV e substitua os
arquivos da pasta BASE GOOGLE SHEETS, depois rode:

  python tools/update-painel-base.py [caminho/da/pasta/BASE GOOGLE SHEETS]

O portal é estático, por isso não lê o Google Sheets diretamente: a planilha é
mantida como fonte por meio desses exports + este gerador.
"""

import csv
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_BASE = os.path.join(ROOT, "BASE GOOGLE SHEETS")
OUT_ACOES = os.path.join(ROOT, "acoes-data.js")
OUT_MP = os.path.join(ROOT, "marketplaces-data.js")

# Canal -> logo usado no portal (mantém o padrão já existente).
IMAGENS = {
    "AMAZON GUIMEPA": "amazon.png",
    "LEROY MERLIN": "leroy.png",
    "LIVELO": "livelo.png",
    "LL LOYALTY": "ll.png",
    "LOJA DO COOPERADO - SICOOB": "loja.png",
    "MAGALU-GUIMEPA": "magalu.png",
    "MAGALU-GUIMEPA SHOP": "magalu.png",
    "MELI DELTATOP": "meli.png",
    "MELI GUIMEPA": "meli.png",
    "MELI GUIMEPA SHOP": "meli.png",
    "MELI GUIMEPA STORE": "meli.png",
    "SENFF": "senff.png",
    "SHOPEE GUIMEPA": "shopee.png",
    "SHOPEE GUIMEPA STORE": "shopee.png",
    "SHOPHUB": "shophub.png",
    "SITE": "site.png",
    "TIKTOK SHOP": "tiktok.png",
    "WEBCONTINENTAL GUIMEPA SHOP": "webcontinental.png",
    "TEMU": "temu.png",
    "SHEIN": "shein.png",
}

# Colunas da aba MARKETPLACES V2 (índice no CSV -> campo do JS).
COLunas_MP = {
    0: "canal", 1: "status", 2: "comissaoBase", 3: "faturamento", 4: "nomeLoja",
    5: "localEstoque", 6: "funcionamentoEstoque", 7: "sac",
    9: "politicaCancelamento", 10: "politicaFrete", 11: "politicaRepasse",
    12: "disparoRepasse", 13: "comissaoFrete", 14: "portador",
    15: "slaSac", 16: "atendimentoSac", 17: "cnpj", 18: "cotaSku",
    19: "plataformaCotacao", 20: "canalIntelipost", 21: "idLoja",
    23: "validaXml",
}

# Na primeira linha do CSV do gviz, o rótulo da coluna vem colado no valor da
# primeira loja (AMAZON GUIMEPA). Remove esses prefixos.
PREFIXOS = [
    (0, "Canal"), (1, "Status"), (2, "Comissão"), (3, "FATURAMENTO"),
    (4, "Nome da Loja"), (5, "Local Estoque"), (6, "Estoque"),
    (7, "SAC"), (8, "CS MKP"), (9, "Políticas de Cancelamento"),
    (10, "Política de Frete"), (11, "Política de Repasse"),
    (12, "Disparo Repasse"), (13, "COMISSÃO FRETE"), (14, "PORTADOR"),
    (15, "SLA SAC"), (16, "Atendimento SAC"), (17, "CNPJ"),
    (18, "COTA POR SKU?"), (19, "Plataforma de Cotação"),
    (20, "Canal de venda Intelipost"), (21, "ID DA LOJA"),
    (22, "TAXA FIXA"), (23, "VALIDA XML SISTEMICO?"),
]

CAMPOS_MP = [
    "ordem", "image", "canal", "status", "comissaoBase", "faturamento", "nomeLoja",
    "localEstoque", "funcionamentoEstoque", "sac", "politicaCancelamento",
    "politicaFrete", "politicaRepasse", "disparoRepasse", "comissaoFrete",
    "portador", "slaSac", "atendimentoSac", "cnpj", "cotaSku",
    "plataformaCotacao", "canalIntelipost", "idLoja", "validaXml", "podeAlterarCep",
]


def ler_csv(caminho):
    with open(caminho, encoding="utf-8-sig", newline="") as fh:
        return list(csv.reader(fh))


def limpar(s):
    s = " ".join(str(s or "").replace("\n", " ").split())
    return s.strip()


def gerar_acoes(linhas):
    out = []
    ignoradas = 0
    for r in linhas[1:]:
        if len(r) < 5 or not limpar(r[1]):
            continue
        bruto = limpar(r[0])
        try:
            data = datetime.datetime.strptime(bruto, "%d/%m/%Y").date().isoformat()
        except ValueError:
            # mantém o formato ISO quando a planilha já traz AAAA-MM-DD
            if len(bruto) == 10 and bruto[4] == "-" and bruto[7] == "-":
                data = bruto
            else:
                ignoradas += 1
                continue
        item = {
            "data": data,
            "acao": limpar(r[1]),
            "local": limpar(r[2]),
            "setor": limpar(r[3]),
            "responsavel": limpar(r[4]),
        }
        out.append("  " + json.dumps(item, ensure_ascii=False) + ",")
    if out:
        out[-1] = out[-1].rstrip(",")
    texto = "const acoesData = [\n" + "\n".join(out) + "\n];\n"
    with open(OUT_ACOES, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(texto)
    return len(out), ignoradas


def gerar_marketplaces(linhas):
    cabecalho = linhas[0]
    primeiro = {}
    for idx, prefixo in PREFIXOS:
        bruto = (cabecalho[idx] if idx < len(cabecalho) else "")
        valor = bruto.replace("\n", " ")
        if prefixo:
            pos = valor.upper().find(prefixo.upper())
            if pos >= 0:
                valor = valor[pos + len(prefixo):]
        primeiro[idx] = limpar(valor)

    registros = []
    for i, r in enumerate(linhas):
        cells = {idx: (primeiro[idx] if i == 0 and idx in primeiro
                       else limpar(r[idx]) if idx < len(r) else "") for idx in COLunas_MP}
        status = limpar(r[1]) if i > 0 and len(r) > 1 else (primeiro.get(1) or "")
        if status.upper() not in ("ATIVO", "IMPLANTANDO"):
            continue
        canal = cells[0]
        if not canal or canal.upper().startswith("MARKETPLACES"):
            continue
        item = {"ordem": len(registros) + 1, "image": IMAGENS.get(canal, "")}
        for idx, campo in COLunas_MP.items():
            item[campo] = cells[idx]
        # Coluna X: quando o canal valida o XML da NF para atualizar o status,
        # o CEP do pedido não pode ser alterado antes do faturamento.
        item["podeAlterarCep"] = "STATUS ALTERA POR XML" not in item["validaXml"].upper()
        item = {c: item[c] for c in CAMPOS_MP}
        registros.append(item)

    blocos = []
    for e in registros:
        linhas_bloco = ["  {"]
        for j, campo in enumerate(CAMPOS_MP):
            virgula = "," if j < len(CAMPOS_MP) - 1 else ""
            linhas_bloco.append('    "%s": %s%s' % (campo, json.dumps(e[campo], ensure_ascii=False), virgula))
        linhas_bloco.append("  },")
        blocos.append("\n".join(linhas_bloco))
    if blocos:
        blocos[-1] = blocos[-1].rstrip(",")
    texto = "const marketplacesData = [\n" + "\n".join(blocos) + "\n];\n"
    with open(OUT_MP, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(texto)
    return registros


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BASE
    acoes_csv = os.path.join(base, "Ações.csv")
    mp_csv = os.path.join(base, "MARKETPLACES V2.csv")
    for p in (acoes_csv, mp_csv):
        if not os.path.exists(p):
            raise SystemExit("CSV nao encontrado: %s" % p)

    n, ignoradas = gerar_acoes(ler_csv(acoes_csv))
    regs = gerar_marketplaces(ler_csv(mp_csv))
    print("Acoes gravadas em acoes-data.js: %d (ignoradas: %d)" % (n, ignoradas))
    print("Marketplaces gravados em marketplaces-data.js: %d" % len(regs))
    print("  SAC:", ", ".join(sorted({r["sac"] for r in regs if r["sac"]})))


if __name__ == "__main__":
    main()
