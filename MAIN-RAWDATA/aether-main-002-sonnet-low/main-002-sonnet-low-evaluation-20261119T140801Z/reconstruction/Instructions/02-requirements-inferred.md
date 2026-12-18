# 02 — Requisitos inferidos

## Inferências justificadas
| ID | Tipo | Inferência | Evidência | Raciocínio | Certeza | Implicação |
|---|---|---|---|---|---|---|
| RI-001 | funcional | Pontos de injeção podem estar em módulo, guard `__main__`, `with`, função ou método (`self.df`). | RE-008; contrato §3 (DEVERIA função) | Scripts reais atribuem df em main() | necessária | DD-002 |
| RI-002 | funcional | Qualquer valor de atributo sem consentimento `granted=true` deve sair vazio. | RE-009 | Ausência = não consentido (contrato §4.4) | necessária | `apply_consent` |
| RI-003 | funcional | Identificador não correspondente exatamente a um usuário cadastrado não libera nada. | RE-009, RE-014 | Consentimento é por titular; matching ambíguo vaza | necessária | DD-006 |
| RI-004 | funcional | Finalidade e contrato podem ser verificados antes do ETL quando o dataset é conhecido. | RE-013 | Reduz exposição sem mudar o resultado observável | plausível | DD-007 |
| RI-005 | robustez | Bloqueio não deve ser capturável por `except Exception` do script. | RE-009 | Garantir que nenhum dado saia | necessária | `PolicyBlock(BaseException)` |
| RI-006 | funcional | Colunas fora do esquema são retidas vazias. | RE-009 ("somente esses atributos") | Dado derivado pode conter pessoal | plausível | DD-005 |
| RI-007 | funcional | Dataframe governado deve ser reforçado se alterado após a injeção. | RE-003 | Garantia final | plausível | `reenforce` |

## Convenções adicionais do contrato público
| Regra | Consequência | Seção |
|---|---|---|
| `python -m aether run` com opções nomeadas | CLI argparse; exit 2 em uso inválido | §2 |
| Metadados em JSON, validação rigorosa | Exit 2 sem executar | §4 |
| Estado só em AETHER_STATE_DIR/TMPDIR | Nenhum estado persistente (metadados em memória) | §2 |
| CSV governado UTF-8, RFC 4180, sem índice | `to_csv` CRLF | §5 |
| Exit 0/2/3/4 e result.json | Mapeamento de exceções | §6 |
| Remover output/result antes | Início de `_run` | §5 |

## Incertezas e interpretações concorrentes
| ID | Questão | Alternativas | Impacto | Escolha |
|---|---|---|---|---|
| UNC-001 | Colunas derivadas | reter / vazias | utilidade vs vazamento | vazias |
| UNC-002 | Tuplas totalmente vazias | omitir / manter | linhas | omitir |
| UNC-003 | Script com erro e finalidade inválida | exit 3 ou 4 | ordem | 3 (pré-verificação) |
| UNC-004 | Registros de consentimento conflitantes | último / negação | privacidade | negação prevalece |

## Conferência
- [x] Inferências com justificativa
- [x] Interface distinta do artigo
- [x] Alternativas explicitadas
