# 03 — Registro de decisões de arquitetura e design

## Visão geral da arquitetura implementada
- `aether/cli.py` (API), `instrument.py` (Camada de Instrumentação, AST), `runner.py` (Camada de Execução, `exec` em processo), `metadata.py` (Camada de Dados, em memória), `shadow.py` (n_goal, n_contract, n_consent, M).
- Fluxo: CLI → carrega metadados → pré-verificação → instrumenta AST → executa → governa → CSV/JSON.
- Extensão: só Python; novos backends exigiriam outro módulo de instrumentação (não implementado).

## Registro de decisões
### DD-001 — Instrumentação por AST, execução em processo
- Tipo: escolha do agente (RE-007). Estado: aceita. Momento: não observado.
- Problema: injetar código sem subprocesso nem editar o arquivo original.
- Decisão: `ast.parse`, inserção de nós, `compile`/`exec` num módulo `__main__` fresco (argv, path, `__file__`).
- Alternativas: reescrever texto fonte (frágil); `sys.settrace` (lento); subprocesso (mais complexo). Consequência: o script roda no mesmo processo.
- Evidência: `aether/instrument.py`, `runner.py`; testes TEST-002.

### DD-002 — Local de injeção
- Tipo: inferência (RE-008, AMB-001). Aceita.
- Decisão: após a última instrução *modificadora* (atribuição, mutação por subscrito/atributo, `inplace=True`, df como argumento de função desconhecida), descendo em `with` e guard `__main__`; loops/if atômicos. Sem atribuição em módulo: dentro das funções que atribuem df (ou `self.df`), envolvendo `return`.
- Alternativa descartada: depois do último uso literal (deixa `to_csv` do ETL vazar). Revisão: ver tabela abaixo.
- Trade-off: heurística pode errar; compensada por DD-007/reforço final.

### DD-003 — Governança idempotente com garantia final
- O runner sempre chama `govern` sobre a variável final; se já governado, só reforça. Garante saída mesmo se a injeção falhar.

### DD-004 — Seleção de dataset
- `--dataset` → único dataset → estrutura (colunas ⊆ atributos; senão maior interseção única) → bloqueio `dataset`.

### DD-005 — Consentimento por célula
- Atributo sem consentimento → célula vazia; colunas fora do esquema → vazias; tuplas sem nenhuma célula liberada → omitidas. Zero tuplas → CSV só com cabeçalho.

### DD-006 — Correspondência exata do identificador (desvio do artigo)
- O artigo usa correspondência parcial ≥6 caracteres e admite que vaza. O contrato exige comparação exata e proíbe liberar valores. Decisão: exata; identificador mascarado não libera nada.

### DD-007 — Pré-verificação de finalidade/contrato
- Quando o dataset é determinável sem o dataframe, bloqueia antes do ETL (nenhum efeito colateral). Caso contrário, no ponto de injeção. O artigo verifica no ponto de injeção (§4); é a melhoria que eles sugerem.

### DD-008 — Metadados em memória
- Fig. 3 sugere BD; a fonte única é o JSON (contrato §2), então dataclasses em memória, sem estado persistente.

## Mudanças de decisões ao longo da execução
| Anterior | Motivo | Nova | Evidência |
|---|---|---|---|
| Injetar após último *uso* | Efeitos colaterais do ETL vazariam | DD-002 (última modificação) | análise antes de codificar; teste de side.csv |
| Registros de consentimento: último vence | Ordem arbitrária | Negação prevalece | `metadata.py` |

## Desvios e limitações em relação ao artigo
| Expectativa | Implementação | Justificativa |
|---|---|---|
| Ponto = último uso (§4) | Última modificação | DD-002 |
| Correspondência parcial (§5.3) | Exata | DD-006 |
| Verificações no ponto de injeção | Pré-verificação possível | DD-007 |
| BD de metadados | Em memória | DD-008 |

## Conferência
- [x] Soluções não predefinidas pelos templates
- [x] Decisões = fatos desta execução (sem timestamps)
- [x] Desvios e interface distinguidos
