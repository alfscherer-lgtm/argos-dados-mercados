# MEXC — viabilidade e primeira prospecção (16/12/2026, tarde)
Protocolo: adendo MEXC em PROTOCOLO_PROSPECCAO_HL_20261216.md (congelado ~13:10Z, antes dos resultados). Dados: API pública da MEXC pelo navegador do notebook do André. Nenhuma ordem e nenhum acesso à conta dele.

## Viabilidade
- Termos (Acordo do Usuário, versão 22/08/2023): países vedados = Coreia do Norte, Cuba, Sudão, Síria, Irã, Crimeia, China continental, Indonésia, Singapura, Venezuela, EUA e Canadá. Brasil não aparece. Sem restrição de futuros específica por país no texto.
- Regulação brasileira (inferido, não é parecer jurídico): a CVM trata a oferta de derivativos a residentes por corretora estrangeira não registrada como irregular (precedente: Bybit parou os derivativos no Brasil após stop order); o risco recai sobre a corretora (pode cortar o serviço), não sobre o cliente. O marco do BC (Res. 519-521/2025) exige autorização para prestadoras que atendem brasileiros. Obrigações de declarar operações em corretora estrangeira à Receita: confirmar com o contador.
- Servidor nos EUA: a API da MEXC respondeu de um servidor nos EUA em 11/12, mas os termos vedam EUA → robô da MEXC deveria rodar fora dos EUA ou do Brasil (risco de bloqueio da conta).
- Taxas (lidas da API, por par): Spot maker 0% / taker 0,08% (889 pares), 0,20% (199, em geral os novos/pequenos), 0,05% (171). Futuros USDT: maker 0% / taker 0,02% (930 contratos), 150 com taxa zero, 83 com 0,01%/0,04%. Ida e volta taker em futuros = 0,04% (vs 0,09% na Hyperliquid e ~0,10% na Binance).
- Liquidez dos perpétuos: 50º maior contrato ~US$13 mi/dia, 100º ~US$3 mi, 200º ~US$1 mi.
- Histórico grátis: Spot 1 min ~30 dias, 5 min >= 160 dias; perp 1 min ~30-60 dias, 5/15 min ~200 dias, 30/60 min >= 400 dias; funding com histórico longo. Lista de pares mostra só os ATIVOS (deslistados somem → viés de sobrevivência).

## Seeds da Binance fora da Binance (pedido do coordenador)
- MEXC: perpétuo encontrado para 66 das 78 seeds (alguns faltantes podem ser nome diferente: MON, PUMP, TRUMP); em 56 ele já estava aberto 15 min após o 1º negócio no Spot da Binance (na maioria, aberto dias ou semanas ANTES do anúncio). Liquidez hoje: em geral US$0,1–0,5 mi/dia, spread 3–13 bps (exceções: HYPE 49 mi, STRK 28 mi, TAO 23 mi, ONDO 6 mi, ASTER 5 mi).
- Hyperliquid: perpétuo ativo para ~35 das 78 (3 deslistados); volume >US$2 mi/dia só em HYPE, STRK, PUMP, TRUMP, PNUT, TAO, MON, WLFI, ONDO.
- S1 (H-SEED-QUEDA no perp da MEXC, entrada no fecho da vela de 30 min, stop +30%, 24 h, taxa+0,2%+funding): 56 eventos, mediana +3,4%, média +2,7% (IC90 −2,2/+7,4), acerto 59%, stops 11 (20%). Por ano: 2023 −1,3% média (n 5); 2024 −5,9% (n 14); 2025 +11,8% (IC +3,9/+20,3, n 19); 2026 +0,8% (IC −7,0/+8,4, n 18). Operável na MEXC, mas mais fraca que a referência da Binance (+5,7% mediana) e sem vantagem confirmada em 2026. Funding da MEXC só entrou para 2026 (antes ficou zero).

## Moedas novas da MEXC (Spot), listadas 01/06–08/12/2026
- Encontradas 131 listagens ainda ativas (41 são ações tokenizadas "…ON"); só 48 com volume >= US$20 mil na 1ª hora → ~0,26 por dia elegível. Frequência muito abaixo de 15/dia.
- N1 (compra no fim da 1ª hora, sai em 24 h; custo taxa×2 + 0,5%): desenvolvimento n 34, mediana −3,2%, média +8,7% (IC −5,8/+24,9); validação n 14, mediana −4,1%, média −18,2% (IC −34,9/−4,3).
- N2 (mesma entrada, 7 dias): desenvolvimento mediana −16,3%; validação mediana −20%, média −33% (IC −48,6/−20,4), acerto 14%.
- N4 (venda no perp na 1ª hora, stop +30%, 24 h): n 8 e 3, médias −8% e −14% (stops).
- 10× sobre o preço da 1ª hora em até ~20 dias: 0 de 48 elegíveis (uma não elegível, 牛来, fez 36×). 2× em ~20 dias: 32% (dev) e 21% (val).
- Mesmo com o viés de sobrevivência a favor da compra, comprar moeda nova na MEXC perde.

## Conclusão MEXC
Dá para operar da conta do André (Brasil fora da lista vedada; taxa de futuros a mais baixa das três). Nada do que foi testado tem vantagem: as moedas novas perdem e são poucas; a queda das seeds funciona no perp da MEXC só de forma fraca e instável.

## ERRATA (16/12/2026 ~14:30Z, após auditoria independente do gerente)
Correções de apresentação; dados e scripts não mudaram e nenhum teste novo foi feito.
1. Seeds no perp da MEXC (S1): as 56 entradas foram no fecho da 1ª vela de 30 min (entryLagMin = 30 em todas), não aos 15 min. A hipótese literal dos 15 min NÃO foi testada na MEXC.
2. S1: o IC90 −2,2/+7,4% é da MÉDIA (+2,7%); o IC90 da mediana (+3,4%) é −0,4/+8,2%.
3. S1: o pré-registro manda agrupar anúncios conjuntos. Agrupado (44 anúncios), a média cai para +1,25% (IC90 por blocos −3,5/+6,1%); sem o anúncio conjunto 1000CHEEMS+TST (09/02/2025, ~+56%), a média por anúncio vai a −0,03%. A diferença 2025 x 2026 não é estatisticamente demonstrada (permutação p≈0,32). Leitura correta: sem evidência de vantagem.
4. S1: o funding de 2025 NÃO ficou todo zerado: 5 eventos de 2025 têm funding registrado; os de 2023-2024 e parte de 2025 ficaram zerados (paginação).
5. Carteiras Hyperliquid: os 62% x 24% vieram da amostra da madrugada, que não está publicada. Na amostra publicada (rebaixada às 13Z) o resultado é 51% x 23% (dobra recente) e 24% x 24% (dobra anterior). O lucro do decil recente é muito concentrado (sem a melhor carteira, o PnL médio cai de ~US$91 mil para ~US$11 mil).
6. Medianas da MEXC (N1/N2): os valores publicados usam o elemento central superior em amostras pares; pela mediana convencional, N1 −3,7% (dev) / −6,7% (val) e N2 −18,5% / −22,4%. A conclusão (comprar perde) não muda.
7. MEXC "0 de 48 fizeram 10×": a janela coberta foi ~20,8 dias (teto da API), não 30.
