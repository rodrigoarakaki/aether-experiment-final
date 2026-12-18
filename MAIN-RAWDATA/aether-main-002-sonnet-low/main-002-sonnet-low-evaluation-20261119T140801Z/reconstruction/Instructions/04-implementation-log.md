# 04 — Diário de implementação

## 1. Identificação e estado inicial
- ID da tentativa: unknown (diretório `main-claude-sonnet-5-5-low-20261119T130306Z-fd6e29`).
- Artigo: artigo.pdf, SHA-256 bc8941e0…0365 (verificado).
- Ambiente: Linux; Python 3.14.4; pandas instalado no venv de teste: versão mais recente do PyPI na época (não registrada; **não** foi `pandas==3.1.1` explicitamente — não verificado).
- Prompt: `Instructions/PROMPT.md`.
- Fontes externas: nenhuma consultada (nem web). Política Aether: respeitada, sem incidentes observados.

## 2. Cronologia (ordem relativa; timestamps unknown)
| Ordem | Ts | Categoria | Ação | Resultado | Evidência |
|---|---|---|---|---|---|
| 1 | unknown | leitura | PROMPT, contrato, exemplos, artigo (texto + figs 2,3, Tab. 1) | Requisitos extraídos | docs 01 |
| 2 | unknown | implementação | pacote `aether/` + pyproject | criado | arquivos §3 |
| 3 | unknown | teste | exemplos públicos do contrato | exit 0 e 3 conforme esperado | TEST-001 |
| 4 | unknown | teste | suíte unittest | 14 ok | TEST-002 |
| 5 | unknown | documentação | docs 01–05 | feitos | — |

## 3. Arquivos produzidos
`pyproject.toml`, `README.md`, `aether/{__init__,__main__,cli,errors,instrument,metadata,runner,shadow}.py`, `tests/test_aether.py`, `.gitignore`, docs 01–05.

## 4. Testes próprios
| ID | Comando | Estado | Resultado | Falha |
|---|---|---|---|---|
| TEST-001 | `python -m aether run ... etl_minimal.py` (allow / purpose=marketing) | v0.1.0 | exit 0, CSV com nome/cidade restritos; exit 3, sem CSV, block_reason purpose; `--contract-version` = 1.1.0 | nenhuma |
| TEST-002 | `python -m unittest discover -s tests` | v0.1.0 | 14 testes OK (ResourceWarning de arquivos não fechados nos testes) | nenhuma |

Cobrem: filtragem por consentimento, bloqueios e ordem, vigência inclusiva, dataset inexistente/por estrutura, metadados inválidos, remoção de saída antiga, exit 4 (sintaxe, exceção, variável ausente/errada), função/guard/`self.df`, zero tuplas, identificador mascarado.

## 5. Problemas e correções
| ID | Sintoma | Diagnóstico | Correção | Estado |
|---|---|---|---|---|
| ISSUE-001 | Código de `return` e limpeza de `known` escritos de forma confusa na 1ª versão | revisão do código | reescritos antes dos testes | resolvido |

## 6. Benchmarks
Não realizados (overhead do artigo não reproduzido).

## 7. Estado final e pendências
- Concluído com evidência: itens de TEST-001/002.
- Não tratado: múltiplos arquivos/módulos importados pelo ETL; funções sem atribuição local; df reatribuído em loops; correspondência parcial de CPF (omitida deliberadamente); desempenho com 1 mi de linhas não medido; `pandas==3.1.1` específico não verificado.
- Encerramento: tarefa concluída por decisão do agente. Sem logs de tempo.

## 8. Conferência
- [x] Erros conhecidos registrados
- [x] Resultados separados
- [x] Ausência de registro ≠ ausência de ação
