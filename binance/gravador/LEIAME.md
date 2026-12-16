# Gravador contínuo Seeds + memes BNB (gratuito, somente leitura)

- Script: gravador_seeds_bsc.py (+ seeds_lista.json na mesma pasta). Só biblioteca padrão do Python, só GET público
  (data-api.binance.vision, data.binance.vision, api.geckoterminal.com). Sem chave, sem ordens, sem custo.
- Testes (simulados, sem rede): `python3 teste_gravador.py gravador_seeds_bsc.py` e `python3 t2.py` (rodar numa pasta temporária com cópia dos arquivos).
- Rodar (sugestão): pasta ~/argos_gravador_seeds, em tmux ou unidade systemd de usuário com Restart=always:
  `python3 -I gravador_seeds_bsc.py ~/argos_dados_seeds`
- Teste curto ao vivo antes de deixar rodando: `python3 -I gravador_seeds_bsc.py /tmp/gs_teste --uma-volta` e ler /tmp/gs_teste/log.txt.
- Disco: grava em jsonl.gz por dia; estimativa de 5 a 15 MB/dia; para sozinho acima de 3 GB na pasta ou com menos de 5 GB livres no volume.
- Chamadas: GeckoTerminal ~1,5/min (limite público 30/min); Binance data-api 15 fotos de livro/min + 1 lista a cada 6 h; arquivos diários às 03:30 UTC.
- Volta: parar o processo e apagar a pasta de dados. Nada mais é alterado.
- Duração prevista: 2 a 3 semanas; leitura pelo gerente em /mnt/project-files/seeds/ a partir dos arquivos publicados no branch dados-seeds-binance.
- Limitações conhecidas: o GeckoTerminal mostra só os últimos ~300 negócios por consulta (pools muito ativas podem ter lacunas entre marcos); sem livro do perpétuo (fapi bloqueado nos EUA); os brutos de aggTrades são resumidos por hora e descartados.
