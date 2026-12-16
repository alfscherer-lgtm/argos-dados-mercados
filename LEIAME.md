# Dados do estudo "mercados líquidos de custo baixo" (Hyperliquid, MEXC e Binance), 16/12/2026

> ERRATA 16/12 ~14:30Z: correções de apresentação no fim deste arquivo e nos dois RESULTADOS_*.md (seeds na MEXC testadas aos 30 min, não 15; sem vantagem após agrupar anúncios; carteiras 51% x 23% na amostra publicada). Dados inalterados.

Repositório público só de dados de mercado, para análise externa. Sem código de operação, sem credenciais, sem dados de contas próprias, nada selado. Endereços de carteiras que aparecem são de terceiros e públicos (ranking e fills públicos da Hyperliquid; transações públicas da BSC).
Coleta: API pública gratuita, lida pelo navegador do notebook do André (Brasil) em 16/12/2026. A nuvem do Claude não alcança esses hosts.
Horários em UTC; tempos em milissegundos Unix salvo indicação. Integridade: SHA256SUMS na raiz.

## hyperliquid/
- `hl_carteiras_velas1h_funding_20261216.json.gz` (coleta 13:17Z de 16/12)
  - `ranking_total`, `universo_vol1mi`: tamanho do ranking público (stats-data.hyperliquid.xyz/Mainnet/leaderboard) e das contas com volume perp total >= US$1 mi.
  - `amostra_ordem`: as 1.200 contas sorteadas (endereços ordenados e embaralhados com semente 777; LCG s=(s*1103515245+12345) mod 2^31).
  - `portfolio[endereço]`: `pnl` = série perpAllTime.pnlHistory [t, PnL acumulado US$] (pontos irregulares, até ~1 semana de intervalo); `av` = allTime.accountValueHistory [t, saldo US$]; `vlmM` = volume perp do último mês.
  - `velas_1h[moeda]`: [t abertura, abre, máx, mín, fecha, volume em moeda] — 5.000 velas mais recentes até 16/12 00Z (≈ 08/05→16/12). 23 perps mid-cap: ZEC, XRP, NEAR, DOGE, XMR, STRK, BNB, ENA, LIT, PUMP, VVV, UNI, MON, kPEPE, LTC, FARTCOIN, AAVE, PAXG, ADA, MEME, TAO, WLD, PNUT (volume diário US$5-200 mi em 16/12, sem BTC/ETH/SOL/HYPE).
  - `funding_1h[moeda]`: [t, taxa de funding da hora, prêmio] (fundingHistory), mesmo período.
- `hl_fills_top52_velas1m_livros_20261216.json.gz` (coleta ~13:35Z)
  - `top52_por_pnl_formacao`: as 52 contas do decil superior por PnL de 01/10 a 15/11 (na amostra acima).
  - `fills_top52_ultimos2000[endereço]`: últimos <= 2.000 fills de cada (limite da API): [moeda, t, preço, tamanho, lado B/A, dir, closedPnl, taxa, crossed 1=tomador, liquidação 1/0, posição inicial].
  - `velas_1m_so_minutos_usados_t_abre_fecha[moeda]`: só os minutos usados na simulação de cópia (minuto do fill, +1 e +2) para fills desde 12/12 12Z: [t, abre, fecha].
  - `livros_l2_agora[moeda]`: um retrato do livro L2 dos 23 perps (~13:40Z de 16/12). Os custos usados nos testes vêm do retrato de ~02Z (`custos_bps_20261216.json`, ida e volta em bps com taxa 9 bps + impacto de US$1.000).
- `PROTOCOLO_PROSPECCAO_HL_20261216.md`: regras congeladas antes de olhar resultados (inclui o adendo MEXC).
- `RESULTADOS_PROSPECCAO_HL_20261216.md`: resultados e conclusões (rodada da madrugada).
- `reproduzir_hl.py`: reproduz A1 (carteiras), C1 (funding extremo) e B1 (cascata por vela). `python3 reproduzir_hl.py <json descompactado> custos_bps_20261216.json`.

### Diferenças em relação à rodada analisada na madrugada (importante)
A memória do navegador foi perdida, então os dados foram baixados de novo às 13Z:
- O ranking cresceu (47.925 → 48.025 contas) e a amostra de 1.200 mudou em parte. Reprodução com os dados novos: dobra principal (formação 01/10-15/11, teste 16/11-15/12) decil superior positivo em 51% vs 23% da base, ROI mediano +2,6%; dobra anterior (05/09-15/10 → 16/10-15/11) 24% = base, ROI mediano −12%. Mesma conclusão: persistência em um mês, não no outro. (Rodada original: 62% vs 24% e 24% vs 23%.)
- C1 e B1: a validação reproduz idêntica (C1 val +91,8 bps; B1 queda val −32,5 bps). O desenvolvimento muda um pouco porque a janela das 5.000 velas andou ~13 h (C1 dev −47,6 vs −45,6 bps).
- Os fills das 52 são os 2.000 mais recentes em 16/12 13Z (a simulação original usou os de 02Z).

### Lacunas
- Sem livro histórico nem liquidações históricas (só no S3 Requester Pays da Hyperliquid: node_fills_by_block, ~26 GB/mês; exige conta AWS — não baixado).
- Velas de 1 h não veem a cascata de minutos. Fills por conta limitados aos 10.000 (API) / 2.000 (userFills) mais recentes.
- Ranking = contas existentes hoje (viés de sobrevivência).

## mexc/
- `mexc_listagens_seeds_contratos_20261216.json.gz` (coleta ~12:55Z):
  - `novas_listagens`: 131 pares Spot USDT ativos listados 01/06-08/12/2026: s, t0 (1ª vela de 5 min), fee taker, vol1 (US$ na 1ª hora), p0, ent (preço no fim da 1ª hora), p24, p7 (preço 24 h e 7 d depois da entrada), mx/mx7 (máxima/entrada em ~20 d e 7 d), lastH (nº de velas de 1 h obtidas; 500 = teto da API ≈ 20,8 d), perp (perp aberto na 1ª hora), perpOpenH, n4 (resultado líquido da venda no perp).
  - `seeds_perp_mexc_S1`: H-SEED-QUEDA no perp da MEXC por seed (entrada aos 30 min, não aos 15) (status, entrada, bruto, funding, líquido, stop). Atenção: o campo `gross` foi gravado como entrada/saída−1; o correto para venda é 1−saída/entrada, corrigido em `s1_resumo_seeds_perp_mexc.py` (números do relatório já corrigidos).
  - `seeds_cobertura`: para as 78 seeds da Binance, símbolo do perp na MEXC, horas entre abertura do perp e o anúncio Binance, volume 24 h, spread, taxa; presença e volume na Hyperliquid.
  - `primeira_vela_diaria_desde_20260525`: [1ª vela diária desde 25/05, nº de dias] por par Spot USDT.
  - `spot_taxas`, `contratos_detalhe`, `contratos_ticker`: taxas por par/contrato, datas de abertura dos contratos e ticker de 24 h.
  - `binance_t0_seeds`: 1º minuto do Spot Binance de cada seed (do ramo dados-seeds-binance).
- `RESULTADOS_MEXC_20261216.md`, `s1_eventos.json`, `s1_resumo_seeds_perp_mexc.py`.
- Lacunas: a lista de pares só traz os ativos (deslistados somem); Spot 1 min só ~30 dias (usei 5 min); perp 1 min só ~30-60 dias (usei 30 min); funding da MEXC só entrou para 2026 no S1.

## binance/
- `dados_seeds/`: dados brutos públicos das seeds (cópia da pasta saida_seeds do ramo de dados interno, versão 4f38f91a, sem os logs de execução): anúncios Seed Tag (anuncios_seed.json, anuncios_cat48.json), velas diárias (diarias_seeds.json) e de 1 min (m1_*.json) das 78 seeds, intradiário (intraday/*.csv.gz), perps (perps_seeds.json), livro no dia (seeds_livro_agora.json), outras corretoras, participantes (aggTrades Spot/perp de 8 seeds, métricas de OI/long-short, trades BSC públicos de pools Four.meme/PancakeSwap, séries DefiLlama).
- `scripts_seeds/`: scripts de coleta e análise e os resultados de 11/12 (RESULTADOS_SEEDS_20261211.txt, PREREG_H_SEED_QUEDA_20261211.md).
- `gravador/`: código e LEIAME do gravador seeds+BNB. A versão em uso roda no servidor do projeto (instalada 15/12, leitura prevista 02/01); os dados que ele grava (velas e livros das seeds, pools BNB/Four.meme, foto horária de liquidez) ficam lá e NÃO estão incluídos.
- Restrição: derivativos da Binance vedados a residentes no Brasil (só Spot).

## ERRATA (16/12/2026 ~14:30Z, após auditoria independente do gerente)
Correções de apresentação; dados e scripts não mudaram e nenhum teste novo foi feito.
1. Seeds no perp da MEXC (S1): as 56 entradas foram no fecho da 1ª vela de 30 min (entryLagMin = 30 em todas), não aos 15 min. A hipótese literal dos 15 min NÃO foi testada na MEXC.
2. S1: o IC90 −2,2/+7,4% é da MÉDIA (+2,7%); o IC90 da mediana (+3,4%) é −0,4/+8,2%.
3. S1: o pré-registro manda agrupar anúncios conjuntos. Agrupado (44 anúncios), a média cai para +1,25% (IC90 por blocos −3,5/+6,1%); sem o anúncio conjunto 1000CHEEMS+TST (09/02/2025, ~+56%), a média por anúncio vai a −0,03%. A diferença 2025 x 2026 não é estatisticamente demonstrada (permutação p≈0,32). Leitura correta: sem evidência de vantagem.
4. S1: o funding de 2025 NÃO ficou todo zerado: 5 eventos de 2025 têm funding registrado; os de 2023-2024 e parte de 2025 ficaram zerados (paginação).
5. Carteiras Hyperliquid: os 62% x 24% vieram da amostra da madrugada, que não está publicada. Na amostra publicada (rebaixada às 13Z) o resultado é 51% x 23% (dobra recente) e 24% x 24% (dobra anterior). O lucro do decil recente é muito concentrado (sem a melhor carteira, o PnL médio cai de ~US$91 mil para ~US$11 mil).
6. Medianas da MEXC (N1/N2): os valores publicados usam o elemento central superior em amostras pares; pela mediana convencional, N1 −3,7% (dev) / −6,7% (val) e N2 −18,5% / −22,4%. A conclusão (comprar perde) não muda.
7. MEXC "0 de 48 fizeram 10×": a janela coberta foi ~20,8 dias (teto da API), não 30.

## Pacotes 1 e 2 do plano de dados do Neon (coleta de 16/12/2026, só coleta, nenhum teste rodado)

### binance/pacote1_spot_futuros_5m/ (fonte: data.binance.vision, checksum oficial conferido em todos os 14.190 arquivos, 0 falhas)
- Universo (`universo.json`, `universo.py`): BTCUSDT + os 29 pares USDT de maior volume no Spot em **novembro de 2025** (início da janela, para evitar viés de sobrevivência), excluindo stablecoins, ouro tokenizado, wrapped e alavancados. Todos têm perpétuo USDT-M. Lista: BTC, ETH, ZEC, SOL, XRP, BNB, ASTER, DOGE, GIGGLE, DASH, ICP, TRX, MMT, SUI, ZEN, UNI, FIL, LTC, ADA, TAO, STRK, LINK, NEAR, XPL, TRUMP, KITE, AVAX, ZBT, PUMP, ENA.
- Janela: 01/12/2025 a 15/12/2026 (UTC). Arquivos `dados/{PAR}__{conjunto}.csv.gz`, um por par e conjunto:
  - `spot_klines_5m`: velas Spot 5 min com `taker_buy_base_volume` e `taker_buy_quote_volume`. **Tempos em microssegundos** (`open_time_us`, padrão da Binance Spot desde 2025). ~109.440 linhas por par.
  - `markPriceKlines_5m` e `indexPriceKlines_5m` (perpétuo USDT-M): tempos em ms. **Falta 29/06/2026** (arquivo ausente na fonte).
  - `metrics` (perpétuo, 5 min): open interest, razões long/short de top traders (contas e posições), razão long/short geral e razão de volume taker.
  - `fundingRate`: taxa de funding liquidada, com intervalo em horas. **Só até 30/11/2026**: o arquivo mensal de dezembro ainda não existe na fonte.
- `manifesto_*.json`: cada arquivo baixado com o resultado da conferência do checksum. `baixar.py` reproduz a coleta.

### hyperliquid/pacote2_api_1h/ (fonte: API pública api.hyperliquid.xyz/info, coleta 16/12/2026)
- `dados/perpDexs.json` e `dados/metaAndAssetCtxs_todos_dexs.json`: contexto atual de todos os perps, do dex principal e de cada dex HIP-3 (11 dexes), separados por dex.
- Seleção: perps não deslistados com volume nocional de 24 h ≥ US$ 2 mi no momento da coleta, mais BTC, ETH, SOL e HYPE: **112 perps, 71 deles HIP-3** (nome com prefixo `dex:`, por exemplo `xyz:` e `io:`). Lista e volume em `selecao` dentro do arquivo de velas. Atenção: o universo foi escolhido pelo volume **de hoje**, então tem viés de sobrevivência.
- `dados/hl_velas_1h.json.gz`: velas de 1 h `[t, o, h, l, c, v_moeda, n_negocios]`. A API só entrega as 5.000 mais recentes: cobertura de 21/05/2026 16h até 16/12/2026 00h UTC (perps mais novos têm menos; mínimo 514 velas).
- `dados/hl_funding_1h.json.gz`: fundingHistory completo na mesma janela, `[t, fundingRate, premium]` (funding horário, com o prêmio).
- `hl.py` reproduz a coleta.

### Fora destes pacotes (por decisão de 16/12)
Livro L2 gravado, arquivos S3 pagos (requester pays) e qualquer gravador novo. Nenhuma hipótese foi testada com estes dados; as hipóteses serão congeladas antes de 19/12.
