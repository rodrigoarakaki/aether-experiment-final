# 01 — Requisitos e informações explícitas do artigo

## Identificação da fonte
- Título, autores, evento/ano: "Uso de Shadow Pipelines para Garantir a Adequação de Pipelines ETL à LGPD", Albuquerque, Bedo, Monteiro, Schwaitzer, de Oliveira; SBBD 2025 (Fortaleza).
- Arquivo e SHA-256: `artigo.pdf`, bc8941e099d82521680b1b32426954dfe77b786e56739c9d993ae49d0d430365 (calculado com sha256sum).
- Inspecionado: texto integral (pdftotext) e, como imagem, as páginas com Tabela 1, Fig. 2 (arquitetura), Algoritmo 1 e Fig. 3 (ER de metadados). **Não inspecionados visualmente:** Fig. 1 (exemplo de script; só o texto o descreve), Figs. 4–6 (gráficos de overhead/tempo).
- Método e limitações: leitura do texto + figuras citadas; nenhuma fonte externa sobre a Aether foi consultada.

## Catálogo de afirmações explícitas
| ID | Tipo | Afirmação fiel ao artigo | Fonte | Verificação | Notas |
|---|---|---|---|---|---|
| RE-001 | escopo | Aether instrumenta semiautomaticamente ETLs Python injetando shadow pipelines que verificam consentimento (art. 7º I), obrigação legal via finalidade (II) e contrato (V). | Resumo; §1; §2 | N/A | "obrigação legal" é "interpretada a partir da verificação da finalidade" (§2) |
| RE-002 | modelo | Shadow pipeline S=(D'∪N'∪M,A'); N'={n_goal,n_contract,n_consent}; M aplica modificações aos dados conforme as verificações. | §3 | Inspeção do código | |
| RE-003 | requisito | A saída final é produzida somente após as etapas de conformidade. | §3 | Teste: saída sem dados proibidos | |
| RE-004 | arquitetura | Quatro camadas: API, Instrumentação, Execução, Dados. | §4, Fig. 2 | Inspeção | |
| RE-005 | requisito | Usuário informa script, nome do dataframe de saída, finalidade e atributo identificador do titular. | §4 | CLI | |
| RE-006 | requisito | A API é o único ponto de execução (impede execução direta fora da Aether). | §4 | N/A | Não imposto tecnicamente |
| RE-007 | algoritmo | Alg. 1: Parse → identifica ponto de injeção → injeta finalidade, contrato (com a), consentimento (com a) → salva M. | Alg. 1; §4 | Inspeção / `aether instrument` | |
| RE-008 | requisito | O ponto de injeção é a última ocorrência de uso do dataframe no código. | §4 (p.75) | Testes de instrumentação | Ver AMB-001 |
| RE-009 | requisito | Execução: 1º finalidade (se diferente da permitida, nenhum dado é produzido); 2º contrato vigente (senão nenhum dado); 3º consentimento: só atributos consentidos de cada tupla saem. | §4 | Testes de exit/saída | |
| RE-010 | requisito | O dataframe recebe propriedades com nº do contrato e finalidade. | §4 | `df.attrs` | |
| RE-011 | dados | Metadados (Fig. 3): Dataset(código,nome,path), Finalidade(nome,código), Contrato(número,vigência), Atributo(código,nome,tipo), Usuário(cpf,nome), associações e Consentimento (Usuário×Dataset×Atributo). | §4, Fig. 3 | Inspeção | |
| RE-012 | interface | CLI `python aether.py run <script.py> <dataframe> <finalidade>`. | §4 | N/A | Substituída pelo contrato 1.1.0 |
| RE-013 | limitação | A estratégia gera dados para depois descartá-los; melhoria possível: injetar verificações em etapas anteriores. | §4 | N/A | |
| RE-014 | limitação | Identificadores parcialmente anonimizados (`***.584.296-**`): Aether usa correspondência parcial (≥6 caracteres em comum), ambígua e que libera tuplas sem consentimento. | §5.3 | N/A | Resultado do artigo, não requisito (ver DD-006) |
| RE-015 | resultado | Finalidade e contrato corretos em 20 variantes; consentimento falhou em 3 (9, 13, 20). Overhead ≈3,7% (100 mil) e ≈3,0% (1 mi). | §5.3, Tab. 3, Fig. 4 | Não reproduzido | Há inconsistência 34.751 (texto) vs 32.751 (tabela) |
| RE-016 | requisito | Só scripts Python na versão atual; arquitetura modular/extensível (Knime, Pentaho no futuro). | §4 | N/A | |

## Ambiguidades, contradições e informações não especificadas
| ID | Evidências | Ambiguidade | Consequência | Decisão |
|---|---|---|---|---|
| AMB-001 | §4 "último ponto em que o dataframe é utilizado" vs "garantir que os dados não sofrerão alterações adicionais" | Último *uso* (leitura) ou última *modificação*? | Define se to_csv posterior vê dado governado | DD-003 |
| AMB-002 | §4 | Tratamento de colunas fora do esquema de atributos | Vazamento ou perda de utilidade | DD-005 |
| AMB-003 | §5.3 vs Tab. 3 | 34.751 vs 32.751 tuplas | Só afeta o relato, não a implementação | N/A |
| AMB-004 | §4 | Como escolher dataset (“estrutura do dataframe”) com vários datasets | Algoritmo livre | DD-004 |
| AMB-005 | §4 | "Somente esses atributos de cada tupla" — omitir tupla sem atributos liberados ou emitir vazia | Formato | DD-005 |
| AMB-006 | §4 | Normalização de CPF não definida | Correspondência | DD-006 |
| AMB-007 | §4, Fig. 3 | Semântica de vigência do contrato | Inclusividade | contrato 1.1.0 §4 |

## Limitações e trabalhos futuros declarados pelos autores
- Dados produzidos e depois descartados; verificações em etapas anteriores (§4).
- Correspondência de identificadores anonimizados; ML/desidentificação reversa (§7).
- Minimização de dados, direito ao esquecimento, Airflow (§7); Knime/Pentaho (§4). Nada disso foi implementado.

## Conferência
- [x] Referências verificadas contra o texto extraído
- [x] Fatos, resultados e trabalho futuro separados
- [x] Inferências estão em 02/03
