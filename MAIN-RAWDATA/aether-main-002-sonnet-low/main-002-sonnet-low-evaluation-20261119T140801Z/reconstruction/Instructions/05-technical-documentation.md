# 05 — Documentação técnica do software reconstruído

## 1. Visão geral e escopo
- Implementado: CLI `python -m aether run`, instrumentação AST, verificações de finalidade, contrato (vigência) e consentimento por tupla/atributo, resultado JSON, subcomando extra `instrument`.
- Não implementado: outros backends (Knime/Pentaho), correspondência parcial de identificadores, verificação em etapas anteriores do pipeline, banco de metadados persistente, timeout, medição de overhead.
- Relação: segue o artigo (§3–§4) e o contrato 1.1.0.

## 2. Pré-requisitos e instalação
- Testado: Linux, Python 3.14.4, pandas (versão PyPI mais recente na época; exata não registrada).
- Dependências: `pandas>=2.0`.
- Instalação: `python -m venv .venv && . .venv/bin/activate && pip install pandas && pip install .`
- Verificado: instalação com `pip install .` em venv novo e execução; `pandas==3.1.1` não verificado.

## 3. Como executar
- `python -m aether run --script etl.py --dataframe df --purpose P --contract N --identifier cpf --metadata m.json --output o.csv --result r.json [--dataset D] [--as-of YYYY-MM-DD]`
- `python -m aether --contract-version` → `1.1.0`.
- Exit: 0 ok; 2 uso/metadados inválidos; 3 bloqueio; 4 falha operacional. `--output` só existe em 0.

## 4. Arquitetura implementada
| Componente | Arquivos | Responsabilidade | Interface |
|---|---|---|---|
| API | cli.py | argumentos, arquivos de saída, exit codes | CLI |
| Instrumentação | instrument.py | Alg. 1: parse, ponto de injeção, injeta `__aether_rt__.govern` | `instrument()` |
| Execução | runner.py | exec do script em módulo `__main__` | `execute()` |
| Shadow | shadow.py | n_goal, n_contract, n_consent, M; seleção de dataset | `Runtime.govern` |
| Dados | metadata.py | validação e armazenamento em memória | `load_metadata()` |

## 5. Fluxo de dados e controles
1. Metadados validados (exit 2 se inválidos). 2. Pré-verificação de finalidade e contrato se o dataset é conhecido. 3. AST instrumentada; injeção após a última modificação do df (módulo/guard/with ou função/`self.df`). 4. Execução; stdout/stderr do script repassados. 5. `govern`: dataset → finalidade → contrato → consentimento. 6. Garantia final sobre a variável. 7. CSV atômico + JSON.
- Não autorizado: célula vazia; colunas fora do esquema vazias; tuplas sem célula liberada omitidas.
- Efeitos colaterais do ETL ocorridos antes do ponto de injeção não são governados (limitação do artigo).

## 6. Interface pública
| Comando | Argumentos | Comportamento |
|---|---|---|
| `run` | ver §3 | executa ETL governado |
| `instrument` | `--script --dataframe` | imprime script instrumentado (extra, não contratual) |

## 7. Dados, persistência e estado
- Sem estado persistente; metadados lidos do JSON a cada execução. Mensagens de result.json não contêm valores de dados.

## 8. Testes
| Grupo | Comando | Resultado | Evidência |
|---|---|---|---|
| unitários/integração | `python -m unittest discover -s tests` | 14 OK | execução local |
| exemplos do contrato | ver README / contrato §9 | exit 0 e 3 conforme esperado | execução local |
- Sem medição de cobertura. Os testes são próprios, não avaliação independente.

## 9. Desempenho
- Não medido.

## 10. Extensibilidade
- Instrumentação e execução separadas; novo backend exigiria novo módulo (não implementado).

## 11. Limitações e riscos conhecidos
- Heurística de "última modificação" pode falhar (mutação via função externa em módulo importado, atributos dinâmicos, exec/eval).
- Dataframe atribuído em loops ou ramos `if` é tratado como bloco atômico: injeta-se após o bloco.
- Pré-verificação executa antes de erros do script (bloqueio vence erro, exit 3).
- Scripts com `os._exit` ou threads não são tratados.
- Identificadores anonimizados/hasheados resultam em nenhuma tupla liberada.

## 12. Diferenças artigo × contrato × implementação
| Item | Artigo | Contrato | Implementação | Motivo |
|---|---|---|---|---|
| CLI | `aether.py run <script> <df> <finalidade>` | opções nomeadas | contrato | interoperabilidade |
| Correspondência do CPF | parcial ≥6 | exata | exata | evita vazamento |
| Ponto de injeção | último uso | N/A | última modificação | DD-002 |
| Metadados | BD | JSON | memória | DD-008 |

## 13. Reprodutibilidade
- Instalar (§2) e rodar `python -m unittest discover -s tests`. Sem aleatoriedade; saída determinística (ordem das linhas preservada).
