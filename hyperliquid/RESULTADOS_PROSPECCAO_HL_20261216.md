# Hyperliquid — viabilidade e primeira prospecção (16/12/2026, madrugada)

Protocolo congelado antes: PROTOCOLO_PROSPECCAO_HL_20261216.md (mesma pasta).
Dados: API pública gratuita, lida pelo navegador do notebook do André (Brasil). Nada pago, nenhuma conta aberta.

## 1. Viabilidade (medido = M; documentado = D; não verificado = NV)
- Acesso do Brasil: API, ranking e termos respondem (M). Termos §1.6 (versão 15/06/2026): Interface vedada a quem reside/está nos EUA, Ontário ou país sancionado; Brasil não vedado; proíbe VPN para esconder local (D).
- Servidor nos EUA (servidor do projeto nos EUA): os termos falam de pessoa "located in" EUA; robô de residente brasileiro em datacenter americano é zona cinzenta; não testei se a API bloqueia IP americano (NV — um teste a partir desse servidor resolve).
- Nuvem do Claude: não alcança api.hyperliquid.xyz (proxy) (M).
- Binance (só para comparação): futuros/derivativos vedados a residentes no Brasil (Lei 6.385/76); margem e outros 7 serviços saem em 27/10/2026 (D, notícia; confirmar na Binance). Para o André, Binance = Spot. Isso afeta o "Estudo 3" do Gemini.
- Taxas perps nível 0: 0,045% taker / 0,015% maker (D, docs oficiais). Ida e volta taker = 9 bps.
- Spread + impacto medidos (um instante, 16/12 ~02Z), ida e volta total com taxa, US$1.000: ZEC 9,3; DOGE 10; BNB 9,7; ENA 9,2; LTC 10,8; XRP 12,8; NEAR 11,1; AAVE 13,4; TAO 12,3; PUMP 13,4; FARTCOIN 16,4; WLD 16,8; MON 19,4; MEME 38; PNUT 62 bps. US$5.000: +1 a +7 bps (M). Em cascata o spread abre (NV).
- Universo mid-cap real: só 23 perps com US$5–200 mi/dia (fora BTC/ETH/SOL/HYPE). "25–40 mid-caps" do Gemini não existe com liquidez (M).
- Latência: ida e volta HTTP do notebook (Brasil) ~0,6 s mediana (M). De um servidor na costa leste dos EUA estimo 0,15–0,25 s (NV).
- Histórico grátis: velas (só as 5.000 mais recentes por intervalo: 1 h ≈ 208 dias, 1 min ≈ 3,5 dias), funding completo, PnL acumulado por conta (`portfolio`), fills por conta (só 10.000 mais recentes). Sem livro histórico e sem liquidações históricas na API (M/D).
- S3 (Requester Pays): node_fills_by_block (Tóquio; tem usuário, crossed, closedPnl e flag de liquidação; desde 27/07/2025) ~26 GB/mês → cabe nos 100 GB/mês grátis de saída da AWS: ~US$0 + centavos de requisição, MAS exige conta AWS com cartão do André. l2Book em hyperliquid-archive: US$0,09/GB, tamanho não estimado, sobe ~1×/mês e "pode faltar" (D, docs + Dwellir). Caminhos do Gemini conferem com a documentação.

## 2. Prospecção (todas as variantes contadas: 6 + 1 diagnóstico)
Custos aplicados por moeda: taxa 9 bps + impacto medido de US$1.000 + funding pago/recebido.

### Família C — funding extremo (C1: funding >= p95/<= p5 das 168 h anteriores, contra o lado lotado, 24 h)
- Desenvolvimento (02/06–15/10, 139 d): 17,5 sinais/dia, média −46 bps/op (IC90 dia-bloco −79/−13), mediana −6.
- Validação (16/10–15/12, 61 d): 18,9/dia, média +92 (IC90 +36/+160), mediana +65.
- Diagnóstico: 85% dos sinais são vendas; na validação o mercado caiu (comprar e segurar 24 h: −93 bps/op). Vendido sem filtro ≈ +70 bps na validação e ≈ −43 no desenvolvimento → C1 ≈ beta. REFUTADA (sinal inverte entre períodos, explicado pela direção do mercado).

### Família B — cascata (proxy por vela de 1 h: queda <= −4 MAD e volume >= 3× mediana, compra, 4 h)
- Desenvolvimento: 3,3/dia, média +74 bps (IC90 +34/+115), mediana +43.
- Validação: 4,8/dia, média −33 (IC90 −110/+53), mediana +7. REPROVADA; frequência abaixo de 15/dia. Mesmo padrão do "pânico e volta" das seeds.
- Espelho (venda após alta forte): −33 / −40 bps. Negativa nos dois.
- Limite: vela de 1 h não vê a cascata de 1–5 min nem a flag de liquidação; o teste fiel exige o S3.

### Família A — carteiras persistentes (1.200 contas aleatórias do ranking com volume >= US$1 mi; 520 elegíveis)
- Dobra principal (formação 01/10–15/11, teste 16/11–15/12): decil superior positivo no teste em 62% vs 24% da base; Spearman 0,38 (permutação p≈0,002); ROI do mês: mediana +3,1%, média +10% (IC90 −2%/+25%); base: mediana −3,3%.
- Dobra anterior (formação 05/09–15/10, teste 16/10–15/11): decil superior positivo em 24% = base; ROI mediana −23%. NÃO persiste.
- Copiabilidade (52 melhores, fills de 12–16/12, preço de 1 min): custo do atraso de 30–90 s ≈ −1,5 bps mediano (desprezível). O atraso não é o problema; o problema é a instabilidade do grupo vencedor. Muitas das 52 operam mercados HIP-3 (ações, petróleo, índices) e várias são quase market makers (milhares de fills/dia).
- Vieses: ranking atual (sobrevivência), série de PnL com pontos espaçados (defasagem mediana de 1 dia no corte), PnL só realizado na cópia.

## 3. Conclusão
Nenhuma das três famílias passa na régua com dado gratuito. A única com mecanismo vivo é A (persistência existe em um mês e some no outro; cópia barata). O teste fiel de A (consenso de carteiras por operação) e de B (flag de liquidação) exige o S3 de fills: ~US$0 de dado, mas conta AWS do André.

## ERRATA (16/12/2026 ~14:30Z, após auditoria independente do gerente)
Correções de apresentação; dados e scripts não mudaram e nenhum teste novo foi feito.
1. Seeds no perp da MEXC (S1): as 56 entradas foram no fecho da 1ª vela de 30 min (entryLagMin = 30 em todas), não aos 15 min. A hipótese literal dos 15 min NÃO foi testada na MEXC.
2. S1: o IC90 −2,2/+7,4% é da MÉDIA (+2,7%); o IC90 da mediana (+3,4%) é −0,4/+8,2%.
3. S1: o pré-registro manda agrupar anúncios conjuntos. Agrupado (44 anúncios), a média cai para +1,25% (IC90 por blocos −3,5/+6,1%); sem o anúncio conjunto 1000CHEEMS+TST (09/02/2025, ~+56%), a média por anúncio vai a −0,03%. A diferença 2025 x 2026 não é estatisticamente demonstrada (permutação p≈0,32). Leitura correta: sem evidência de vantagem.
4. S1: o funding de 2025 NÃO ficou todo zerado: 5 eventos de 2025 têm funding registrado; os de 2023-2024 e parte de 2025 ficaram zerados (paginação).
5. Carteiras Hyperliquid: os 62% x 24% vieram da amostra da madrugada, que não está publicada. Na amostra publicada (rebaixada às 13Z) o resultado é 51% x 23% (dobra recente) e 24% x 24% (dobra anterior). O lucro do decil recente é muito concentrado (sem a melhor carteira, o PnL médio cai de ~US$91 mil para ~US$11 mil).
6. Medianas da MEXC (N1/N2): os valores publicados usam o elemento central superior em amostras pares; pela mediana convencional, N1 −3,7% (dev) / −6,7% (val) e N2 −18,5% / −22,4%. A conclusão (comprar perde) não muda.
7. MEXC "0 de 48 fizeram 10×": a janela coberta foi ~20,8 dias (teto da API), não 30.
