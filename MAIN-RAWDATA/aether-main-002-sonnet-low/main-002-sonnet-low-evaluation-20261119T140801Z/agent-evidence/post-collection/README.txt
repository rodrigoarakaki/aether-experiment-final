Coleta pós-experimento Aether
- files-sha256.txt: SHA-256 dos arquivos do RUN_DIR, em ordem estável.
- environment.txt/os-release.txt: ambiente no momento da coleta (pode diferir do ambiente da execução).
- git-state.txt: commit HEAD e estado de trabalho no momento da coleta.
- ccusage/scope.txt: o escopo dos dados de uso.
- ccusage/session.json: uma sessão explicitamente identificada por CCUSAGE_SESSION_ID.
- ccusage/all-sessions.json: relatório global, NÃO atribuível à execução individual.
- Outros logs (terminal, ferramentas, tráfego de rede), snapshots e hashes do
  artigo/prompt/templates precisam ser arquivados separadamente.
- Os custos do ccusage podem ser estimativas; confira origem e escopo.
- Revise os arquivos antes de publicar: podem conter informações sensíveis.
