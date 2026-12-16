# Acréscimo ao gravador seeds+BNB instalado (v2.2 537bb824): foto de hora em hora da liquidez das pools BNB maduras

Pedido do André (14/12): medir entrada no crescimento da liquidez e saída no esvaziamento nas memes BNB.
Aplicar SOBRE a v2.2 instalada (não substituir pela ea018e01, que foi escrita sobre a v1 e não tem as mudanças da v2.2).
Preservar dados e estado já coletados.

1) Acrescentar esta função antes do laço principal (usa as funções gget, grava e agora da v2.2; ajustar nomes se mudaram):

```python
def foto_pools_maduras():
    """De hora em hora: reserva (liquidez), preco, volume e compradores das ~200 pools mais negociadas e em alta da BNB Chain."""
    t = int(agora() * 1000)
    for rota in [f"/trending_pools?page={p}&duration=24h" for p in range(1, 6)] + [f"/pools?page={p}&sort=h24_volume_usd_desc" for p in range(1, 6)]:
        d = gget(rota)
        for x in (d or {}).get("data", []):
            a = x["attributes"]
            grava("bsc_pools_maduras", {"t": t, "pool": a.get("address"), "nome": a.get("name"), "criada": a.get("pool_created_at"),
                                        "res": a.get("reserve_in_usd"), "preco": a.get("base_token_price_usd"), "fdv": a.get("fdv_usd"),
                                        "vol": a.get("volume_usd"), "tx": a.get("transactions"), "var": a.get("price_change_percentage")})
```

2) No laço: uma chave nova no agendador e a chamada a cada 3.600 s:

```python
        if agora() >= prox["maduras"]: foto_pools_maduras(); prox["maduras"] = agora() + 3600
```
(com "maduras": 0 no dicionário prox).

3) Custo: 10 chamadas por hora ao GeckoTerminal (dentro do limite público), ~200 linhas por hora, < 1 MB/dia comprimido.
4) Teste: o teste simulado da ea018e01 (teste_gravador.py 309961a9) cobre a função; adaptar ao harness da v2.2.
5) Volta: retirar a chamada; os dados novos ficam num arquivo próprio (bsc_pools_maduras).
