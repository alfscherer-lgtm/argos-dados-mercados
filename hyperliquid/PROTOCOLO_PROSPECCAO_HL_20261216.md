# Prospecção Hyperliquid — protocolo congelado antes de ver resultados (16/12/2026 ~01:50Z)

Fonte: API pública gratuita (api.hyperliquid.xyz/info e stats-data.hyperliquid.xyz), acessada pelo navegador do notebook do André (Brasil).
A nuvem do Claude não alcança hosts da Hyperliquid/Binance (proxy).

## Família A — persistência de carteiras (teste A1)
- Universo: contas do ranking público com volume perp total (allTime) >= US$ 1 mi, sem filtro de saldo atual (reduz viés de sobrevivência).
- Amostra aleatória de 1.200 contas (semente 777), embaralhadas depois de ordenar por endereço.
- PnL: série acumulada perpAllTime.pnlHistory do endpoint `portfolio`; valor numa data = último ponto <= data (causal).
- Formação: 01/10–15/11/2026. Teste: 16/11–15/12/2026 (olhado uma vez).
- Elegível: conta com ponto antes de 01/10 e PnL de formação diferente de zero.
- Variante 1 (principal): ranking por PnL em US$ na formação; decil superior vs resto, mediana e % positivo no teste; Spearman formação x teste; bootstrap (contas) IC 90%.
- Variante 2: ranking por PnL / saldo em 01/10 (ROI).
- Total de variantes: 2. Correção: Bonferroni (alfa 0,05/2).
- Teste A2 (copiabilidade) só no decil superior: fração maker (crossed=false) e borda bruta em bps por nocional nos fills do teste; custo de cópia taker = 9 bps de taxa + spread/impacto medidos + deriva de 1–3 s.

## Família C — funding extremo (teste C1)
- Universo: perpétuos não-delistados com volume diário entre US$ 5 mi e US$ 200 mi hoje (mid-caps), excluindo BTC, ETH, SOL.
- Dados: velas de 1 h (até 5.000 mais recentes) e fundingHistory horário.
- Sinal: funding da hora no percentil >= 95 (ou <= 5) dos 7 dias anteriores (168 h, só passado).
- Ação: posição contra o lado lotado (vende se funding alto), entrada na abertura da hora seguinte, saída após 24 h. Custo: 9 bps + spread/impacto medido da moeda + funding efetivamente pago/recebido.
- Divisão: desenvolvimento = tudo até 15/10/2026; validação única = 16/10–15/12/2026.
- Controle ingênuo: mesma moeda e hora, lado aleatório / entrar sempre comprado.
- Uma única variante (sem varrer percentis nem horizontes).

## Família B — cascata (teste B1, proxy sem dado de liquidação)
- Sem histórico gratuito de liquidações na API. Proxy: vela de 1 h com retorno <= -4 x MAD robusto das 168 h anteriores e volume >= 3 x mediana das 168 h anteriores.
- Ação: compra na abertura da hora seguinte, saída após 4 h. Custo igual ao C1.
- Mesma divisão e universo do C1. Uma única variante; simétrico para alta (venda) reportado separado.

# Adendo MEXC (16/12/2026 ~13:10Z, congelado antes de ver resultados)
Pedido do André: incluir a MEXC, inclusive moedas novas. Dados: API pública da MEXC via navegador do notebook.
Profundidade medida: Spot 1 min >= 400 dias; perp 1 min ~30-60 dias, 5/15 min ~200 dias, 30/60 min >= 400 dias.

## S1 — H-SEED-QUEDA transportada para o perp da MEXC (checagem de transferência, não validação)
- Universo: as 78 seeds da Binance (anuncios_seed.json); t0 = 1º minuto do Spot Binance (m1_*.json do ramo dados-seeds-binance).
- Elegível se o perp X_USDT da MEXC já estava aberto em t0+15 min.
- Desvio declarado: velas de 30 min (1 min não existe para o passado) → entrada no fecho da 1ª vela de 30 min que termina >= t0+15 min; stop se máxima >= 1,30× entrada até t0+24 h (−30% −1%); saída no fecho em ~t0+24 h.
- Custos: taker da MEXC no contrato ×2 + 0,20% de deslizamento + funding real da MEXC no intervalo.

## Moedas novas da MEXC (Spot), listadas 01/06–08/12/2026
- Listagem = 1ª vela de 1 min do par USDT. Elegível se volume da 1ª hora >= US$ 20 mil.
- N1: compra no fecho do minuto 60, sai em 24 h. N2: mesma entrada, sai em 7 dias.
- N4: venda no perp da MEXC (se aberto na hora 1) com stop +30%, 24 h.
- Custos: taxa taker do par ×2 + 0,50% de spread/deslizamento ida e volta (premissa conservadora; spread histórico não existe).
- Descritivo: fração que chega a 10× o preço da hora 1 em 30 dias (meta de fundo do André).
- Desenvolvimento: listagens 01/06–30/09; validação única: 01/10–08/12.
- Variantes contadas: S1, N1, N2, N4 = 4 (somam 10 com as 6 da Hyperliquid).
