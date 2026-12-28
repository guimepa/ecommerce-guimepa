# Portal E-commerce Guimepa 2.0

Painel operacional estático (HTML + JavaScript) que consolida as operações de e-commerce da Guimepa:
Marketplaces, Atividades, Ações, Publicações (cronograma Gantt), Campanhas, Cross Docking,
Fornecedores, Transportadoras e Intelipost.

Não possui build nem dependências — basta servir a pasta em qualquer hospedagem estática.

## Como usar

Abra `index.html` em um navegador moderno ou publique a pasta em GitHub Pages / qualquer host estático.

Atalhos:

- `Ctrl + K` — pesquisa global em todas as áreas.
- Botão de menu na barra superior recolhe a sidebar.

## Estrutura

| Arquivo | Conteúdo |
|---|---|
| `index.html` | Única página (CSS + HTML + JS dos módulos). |
| `canais-data.js` | Mapa canônico de canais/lojas usado por Marketplaces e Campanhas. |
| `data.js` | Publicações: fornecedores, Gantt (`months`, `weeks`, `publicationYear`, `ganttSchedule`). |
| `marketplaces-data.js` | Lojas e informações por marketplace. |
| `atividades-data.js` | Atividades da equipe (E-commerce). |
| `suporte-ti-data.js` | Responsabilidades de TI (Suporte). |
| `acoes-data.js` | Histórico de ações. |
| `campanhas-data.js` | Campanhas coparticipadas. |
| `crossdocking-data.js` | Regras de cross docking por fornecedor. |
| `crossdocking-prazos-data.js` | Base de OCs do Cross Docking (OC, NF, emissões, entrada no estoque, itens, financeiro). |
| `crossdocking-config.js` | Configurações protegidas do Cross Docking (hash SHA-256 da senha de edição dos níveis). |
| `foco-comercial-data.js` | Rotinas semanais de foco comercial (agenda + resumo por rotina). |
| `fornecedores-data.js` | Condições comerciais dos fornecedores. |
| `transportadoras-data.js` | Transportadoras e cobertura. |
| `intelipost-data.js` | Regras do Intelipost. |
| `cronogramas-publicacao-data.js` | Cronogramas detalhados por fornecedor (chave = nome em `data.js`). |
| `rastreio-data.js` | URLs de rastreio por transportadora. |
| `assistencia-tecnica-data.js` | URLs de assistência técnica por fornecedor. |

## Como atualizar os dados

Os dados vêm de planilhas (XLSX) e são exportados para os arquivos `*-data.js`.
Ao gerar um novo arquivo:

1. Mantenha **exatamente** os nomes de campos usados pelo código (veja o arquivo atual).
2. Datas sempre no formato `AAAA-MM-DD`.
3. Para `descontoMarketplace` (campanhas) use número; a string `"por sku"` é aceita mas impede somas.
4. Para `canal` use o mesmo nome já existente — as grafias alternativas são reunidas em `canais-data.js`.

### Planilha-base do Google Sheets (Marketplaces e Ações)

A fonte oficial é a planilha "Atividades" do Google Sheets:
https://docs.google.com/spreadsheets/d/1tOq-12bwqbtDS0OCpWUj6NAk4cnMe_nEE2AOlqryDfY/edit?usp=sharing

Como o portal é estático e a planilha é privada, ela é mantida como base por exports CSV locais na pasta
`BASE GOOGLE SHEETS/`:

```
python tools/update-painel-base.py
```

| CSV exportado | Aba do Google Sheets | Arquivo gerado |
|---|---|---|
| `Ações.csv` | Ações | `acoes-data.js` |
| `MARKETPLACES V2.csv` | MARKETPLACES V2 | `marketplaces-data.js` |

Para atualizar, exporte as abas em CSV, substitua os arquivos da pasta e rode o comando. Na aba
MARKETPLACES V2 são consideradas as lojas com status **ATIVO** ou **IMPLANTANDO**. As fotos do SAC ficam
em `logos-equipe/` (incluindo `guilherme.png`).

No painel de Marketplaces, o filtro de **Responsáveis SAC** é acionado pelo KPI (lista vertical em ordem
alfabética, com fotos maiores ao lado do nome); os demais filtros ficam organizados em grade na toolbar.

O campo `podeAlterarCep` é derivado da **coluna X** (`VALIDA XML SISTEMICO?`): quando o valor é
`STATUS ALTERA POR XML`, o canal não permite alterar o CEP antes do faturamento. Nesses casos o card
exibe um alerta em destaque e o painel oferece o filtro **"Pode alterar CEP antes do faturamento?"**.

## Cross Docking

Sub-abas do módulo:

| Sub-aba | Conteúdo |
|---|---|
| **Visão Geral** | Comparação entre nível configurado e média real por fornecedor/marca. |
| **Análise OC** | Prova real OC → NF → Estoque: número da OC e da NF, datas (dd/mm/aaaa), dias de cada etapa, dias totais e financeiro. Filtros por fornecedor, marca, OC, NF, períodos e faixas de dias. |
| **Configuração de Prazos** | Níveis de corte (dias) por fornecedor e condição de pagamento, com a média real da base ao lado. |
| **Desempenho Logístico** | Indicadores de aderência dos fornecedores aos prazos. |
| **Comparativo de Prazos** | Média/P50/P90 da base anterior e da atual agregadas sobre a **mesma janela**. |

### Janela de análise, modos e métricas

- **Janela padrão: últimos 90 dias** (presets 30 / 60 / 90 / Tudo + datas personalizadas), ancorada por
  **`dataOc`** (emissão da OC) e aplicada a todas as sub-abas. A escolha fica no `localStorage`
  (`portalCxdJanelaV1`). O aviso com o intervalo ativo aparece no topo e em cada sub-aba, além de ser
  incluído no export de configuração. OCs sem `dataOc` ficam fora da janela e são contabilizadas à parte.
- **Modos de cálculo** (barra abaixo da seleção de empresa, exibidos somente em **Visão Geral** e
  **Desempenho Logístico**; persistidos em `portalCxdModoV1`):
  - `[CROSS SEM OCS PENDENTES]` (**verde, padrão**): restringe as médias a ciclos realmente entregues e
    desativa o bloco de aging.
  - `[CROSS COM OCS PENDENTES]` (**vermelho**): OCs sem `dataEstoque` entram nas médias com **entrega
    imputada na data da última atualização dos dados** (apenas para recálculo; datas originais
    preservadas) e o bloco *OCs em aberto (aging)* permanece visível à parte (`n`, faixas 0-5 / 6-10 /
    11-20 / >20 du desde `dataOc` até o fim da janela). Por isso a média difere do modo verde
    (ex.: 5,2 du × 4,0 du na janela padrão).
- Os filtros de fornecedores de todas as sub-abas são exibidos em **ordem alfabética**.
- Cálculos e seleção são memoizados (`refDate`, `janelaRange`, `baseFiltrada`, `ciclo`) para responder
  rapidamente à troca de janela, empresa e modo (~20–30 ms).
- **Visão Geral** mostra somente os fornecedores disponíveis para a empresa/CNPJ e janela selecionados,
  no mesmo critério de Desempenho Logístico. **Análise OC** oferece o filtro de recebimento
  (`Todas` / `OCs RECEBIDAS` / `OCs NÃO RECEBIDAS`).
- **Sem cap silencioso de 30 dias**: ciclos >30 du entram nas médias e são sinalizados em "críticos (>30 du)".
- **P90 (sugestão)**: exibido na edição de nível ao lado do prazo configurado, *sem reescrever*
  automaticamente `crossdocking-data.js`; a alteração continua exigindo senha e registrando histórico.

Edição dos níveis: botão ✎ no cartão → exige a senha (só o hash SHA-256 fica em `crossdocking-config.js`)
e um **motivo** de até 60 caracteres. Cada alteração grava data/hora, valor anterior, autor e motivo no
histórico (recolhido por padrão) e fica no `localStorage` do navegador. A toolbar permite **exportar** os
níveis (gera `crossdocking-overrides.json`) e **restaurar** os valores originais do arquivo — a restauração
também exige a mesma senha.

### Atualizar a base do Cross Docking

```
python tools/update-crossdocking.py ["caminho\Cross Docking Prazos Fornecedor_ATUALIZADO_23122026_175937.xlsx"]
```

A **coluna P (`Empresa`)** classifica cada registro em `GMK8`, `GMP`, `DELTATOP` ou `GUIMEPA SC`
(linhas sem empresa recebem `GMK8`). No painel, a barra de empresas usa as logos de `logos-empresas/`
e mantém **"Todas as empresas"** como visualização padrão, filtrando Visão Geral, Desempenho Logístico,
Análise OC e Comparativo de Prazos.

O script lê a planilha (fonte da verdade) e regrava `crossdocking-prazos-data.js`. Em `crossdocking-data.js`
ele preserva os níveis já configurados, aplica `crossdocking-overrides.json` (se existir) e inclui
fornecedores novos com prazo inicial = média real arredondada para cima (ou 1 dia quando ainda não há
ciclo completo). A tag **CASA/FERRAMENTAS** da Tramontina vem da coluna O (XLS) da planilha: preenchida →
CASA, vazia → FERRAMENTAS. Vale para as duas razões sociais (TRAMONTINA SUL LTDA e TRAMONTINA SUL SA),
tratadas como o mesmo fornecedor.

O gerador também trata as imperfeições da planilha:

- normaliza o nome do fornecedor quando a célula traz observação colada ou nome truncado
  (`MAKITA ... LTDAFALTOU ITENS`, `O.V.D IMPORTADORA E DISTRIBUID`) e relata cada conversão;
- consolida a mesma OC/NF repetida (linha agrupada `49246,49248,49249` + linha individual), mantendo a
  linha individual e evitando contagem dupla na Análise OC;
- avisa quando falta o arquivo de logo em `logos-marcas/`.
- calcula as estatísticas de fornecedores novos na janela padrão de 90 dias (`CXD_JANELA_DIAS`)
  sem cap de 30 dias, mantendo `prazo = ceil(média)` apenas para fornecedores inéditos;
- exclui `NINJA PARTS` (GUIMEPA SC) da base e dos níveis de corte (`EXCLUIR_FORNECEDORES` /
  `EXCLUIR_MARCAS`).

Para regerar a base anterior bruta usada pelo Comparativo (commit `9454f7e`):

```
python tools/update-comparativo-prazos.py
```

## Convenções importantes

- **Nomes de canais**: a mesma loja pode aparecer como `MAGALU-GUIMEPA` (Marketplaces) e
  `MAGAZINE LUIZA GMK8` (Campanhas). Ambos pertencem ao grupo canônico **Magalu** em `canais-data.js`.
  Não crie grafias novas sem incluí-las no mapa.
- **Imagens**: logos ficam em `logos-marcas`, `logos-transportes`, `logos-marketplaces`,
  `logos-plataformas` e `logos-equipe`. Prefira PNG com dimensão máxima de 400 px (projeto otimizado).
- **Ano do cronograma**: o Gantt usa a constante `publicationYear` em `data.js` (não hardcoded no HTML).

## Manutenção

- A maioria das telas re-renderiza via `innerHTML` — edite com cuidado e teste após mudanças.
- Valide JSON/JS dos arquivos `*-data.js` após exportar (chaves balanceadas, sem duplicatas).
