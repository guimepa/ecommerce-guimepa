# Relatório — Revisão do cálculo de médias de Cross Docking

**Data:** 28/12/2026 · **Projeto:** `Portal_Ecommerce_Guimepa_2.0`
**Backup prévio:** `BACKUP\versao-antes-revisao-medias-28122026.zip` (130 arquivos, ~5,10 MB)
**Status:** alterações aplicadas localmente, **sem commit** (último commit `153c629`).

---

## 1. Principais mudanças

1. **Janela de análise compartilhada** — padrão **últimos 90 dias** (24/09/2026 → 23/12/2026), ancorada por `dataOc`, com presets 30/60/90/Tudo e datas personalizadas, persistidas no `localStorage`. Aviso explícito no topo e em cada sub-aba.
2. **Dois modos radio** (barra abaixo da Empresa; visíveis somente em **Visão Geral** e **Desempenho Logístico**):
   - `CROSS COM OCS PENDENTES` (**vermelho, padrão**): OCs sem entrada em estoque entram na média com **entrega imputada na data da última atualização dos dados (23/12/2026)**, apenas para recálculo — sem alterar as datas originais — e o bloco de aging permanece visível à parte;
   - `CROSS SEM OCS PENDENTES` (**verde**): apenas ciclos realmente entregues entram nas médias; aging desativado.
3. **Fim do cap silencioso de 30 du** em todos os cálculos e geradores; indicador `críticos (>30 du)` e `média / P50 / P90`.
4. **P90 como sugestão** no modal de edição de nível (ao lado do prazo atual), sem reescrever `crossdocking-data.js`; senha e histórico preservados.
5. **Visão Geral filtrada por empresa/CNPJ** e **filtros de fornecedores em ordem alfabética** em todas as sub-abas.
6. **Evolução do Tempo Total** atualizada conforme o modo Cross, com escala robusta (evita achatar a linha por outliers) e maturidade ancorada no fim da janela.
7. **Análise OC**: filtro de recebimento `Todas / OCs RECEBIDAS / OCs NÃO RECEBIDAS`.
8. **Comparativo de Prazos**: base anterior bruta (`9454f7e`) e base atual agregadas sobre a **mesma janela**.
9. **Performance**: memoização de `refDate`, `janelaRange`, `baseFiltrada` e `ciclo` (WeakMap); troca de preset/modo em ~23–24 ms.

---

## 2. Antes × Depois (dados reais, janela padrão de 90 dias)

| Métrica | Antes (cap ≤30, toda a base) | Depois · `SEM PENDENTES` (90d) | Depois · `COM PENDENTES` (90d, imputação) |
|---|---:|---:|---:|
| n entregues / na média | 4.155 | **1.201** | **1.307** (106 imputadas) |
| Média OC → Estoque | 3,80 du | **4,0 du** | **5,2 du** |
| P50 | 2 du | **3 du** | **3 du** |
| P90 (sugestão) | 9 du | **9 du** | **11 du** |
| Críticos >30 du | 0 (cortados) | **1** | **25** |
| OCs em aberto (aging) | não exibido | fora da análise | **106** (28 / 18 / 19 / 41) |

**Por empresa (90 dias, modo sem pendentes):** GMK8 1.050 entregues · média 4,16 · P50 3 · P90 9 · 100 pendentes; DELTATOP 151 · 2,73 · 2 · 7 · 6 pendentes. GMP e GUIMEPA SC não possuem registros na janela de 90 dias.

---

## 3. Prints das principais mudanças

| # | Print | O que demonstra |
|---|---|---|
| 01 | [01-controles-pendentes.png](01-controles-pendentes.png) | Padrão verde `CROSS SEM OCS PENDENTES`, janela de 90 dias, 4.401 registros e empresas disponíveis |
| 02 | [02-modo-sem-pendentes.png](02-modo-sem-pendentes.png) | Modo `CROSS COM OCS PENDENTES` (vermelho) ativo e aviso de entrega imputada em 23/12/2026 |
| 09 | [09-blocos-pendentes.png](09-blocos-pendentes.png) | Modo `COM OCS PENDENTES`: `n na média 1307` (1.201 entregues + 106 imputadas), `5,2 du / P90 11 / críticos 25` + aging `106` |
| 10 | [10-blocos-sem-pendentes.png](10-blocos-sem-pendentes.png) | Modo `SEM OCS PENDENTES`: `n entregues 1201`, `4,0 du / P90 9 / críticos 1` e aging fora da análise |
| 12 | [12-marketplaces-sac-kpi.png](12-marketplaces-sac-kpi.png) | Marketplaces: filtro de SAC no KPI, lista vertical alfabética com fotos maiores |
| 04 | [04-visao-geral-deltatop.png](04-visao-geral-deltatop.png) | Visão Geral filtrada por DELTATOP: somente 3 fornecedores, em ordem alfabética |
| 05 | [05-desempenho-evolucao.png](05-desempenho-evolucao.png) | Evolução do Tempo Total no modo "sem OCs pendentes", com nota de modo e escala sem achatamento |
| 06 | [06-analise-nao-recebidas-hero.png](06-analise-nao-recebidas-hero.png) | Análise OC com `OCs NÃO RECEBIDAS`: 106 registros, 0 com ciclo completo |
| 11 | [11-analise-filtro-recebimento.png](11-analise-filtro-recebimento.png) | Filtro `Recebimento` e lista de fornecedores alfabética |
| 07 | [07-sugestao-p90.png](07-sugestao-p90.png) | Modal de edição exibindo sugestão P90 (4 du, n=45) ao lado do nível atual |
| 08 | [08-comparativo-mesma-janela.png](08-comparativo-mesma-janela.png) | Comparativo na mesma janela: anterior 3,93 du × atual 3,98 du (+0,05 du) |
