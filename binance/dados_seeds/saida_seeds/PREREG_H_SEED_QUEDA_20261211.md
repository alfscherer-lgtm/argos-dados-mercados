# PRÉ-REGISTRO H-SEED-QUEDA (paper) — 11/12/2026

Escolha do André em 11/12/2026 17:47Z: a hipótese de queda vai primeiro para o paper. Registrado pelo gerente geral (autorização permanente de 08/12 para pré-registros).

## Hipótese
Tokens que a Binance lista no Spot com Seed Tag perdem valor depois dos primeiros minutos. Uma venda a descoberto no perpétuo USDT-M, aberta no fecho do minuto 15 do Spot, tem resultado líquido positivo em 24 horas.

## Universo (congelado)
- Toda listagem Spot da Binance cujo anúncio (catálogo 48) traga "Seed Tag" no título, com primeira negociação no Spot DEPOIS de 2026-12-11 18:00Z.
- Elegível só se o perpétuo USDT-M do mesmo token tiver vela de 1 min fechando no minuto 15 do Spot. Se não houver, o evento entra no placar como "sem perpétuo" (conta para a frequência, não para o resultado).
- Anúncios conjuntos (vários tokens no mesmo anúncio) contam como um evento para a incerteza (média do grupo).

## Regra (congelada)
- Entrada: venda a descoberto ao preço de fecho do perpétuo na vela que termina no minuto 15 do Spot (t0 + 15 min).
- Stop: máxima do perpétuo ≥ entrada × 1,30 em qualquer minuto até t0 + 24 h → resultado −30% (sem melhora; deslizamento extra contado abaixo).
- Saída: fecho do perpétuo em t0 + 24 h.
- Lote paper: 100 USDT, 1×, uma posição por token.
- Custos: 0,05% de taxa por lado (taker) + 0,20% de deslizamento ida e volta + soma do funding pago/recebido entre t0+15 min e t0+24 h (arquivo público). No stop, mais 1% de deslizamento.

## Fonte e cálculo
Arquivos públicos data.binance.vision (velas 1 min e funding de futuros USDT-M) e data-api.binance.vision (Spot). Script de cálculo: coleta_perps_seeds.py (sha256 2d3ef3af…). Sem ordens, sem custo, sem instalação: o paper é apurado após cada evento a partir dos arquivos públicos.

## Referência histórica (NÃO conta para a decisão)
46 seeds 2023-2026 com perpétuo: mediana líquida +5,7% (IC90% +2,2% a +10,5%), média +4,2%, acerto 65%, p10 −30%. Funding mediano −0,09% em 24 h (vendido paga), p10 −3,6%. Parâmetros escolhidos nesses dados: espera-se encolhimento.

## Leitura e decisão
- Acumulação sequencial: e-valor por evento com aposta fixa λ = 0,5 sobre o retorno líquido limitado a [−0,35; +1], E_n = Π(1 + λ·r_i). Também mediana, MAD, IC90% por bootstrap, acerto e p10 a cada evento.
- Leitura formal: a cada 10 eventos elegíveis. Mínimo para pedir o real: 10 eventos elegíveis, mediana líquida > 0, limite inferior do IC90% da média > 0 OU E_n ≥ 10, e nenhum evento pior que −35%.
- Parada por fracasso: média líquida < 0 depois de 15 eventos elegíveis, ou E_n ≤ 0,1.
- Regime ("o que mudou?"): comparar cada leitura com as coortes 2025 e 2026 por ano e registrar mudanças na fração de seeds com perpétuo, no funding e no tempo entre anúncio e abertura.

## Fora deste pré-registro
Dinheiro real (só com o André, servidor fora dos EUA, conta com Futuros habilitada para residente no Brasil), outras entradas (minuto 30/60), saídas em 7 dias, H-ANÚNCIO e o recorte das 10 maiores em volume: estudos separados.
