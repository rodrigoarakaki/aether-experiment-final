# RUBRIC — avaliador focado (15 casos) — regras de relatório v1.0

Substitui, **para o avaliador ativo**, a rubrica v0.1 de 64 casos (preservada em `../evaluation-full/RUBRIC.md`, histórica). Nada é pontuado por quantidade de arquivos, testes escritos pelo agente, ADRs ou documentação. **Não há escore global ponderado.**

## 1. Quatro blocos (nunca somados)

| Bloco | Conteúdo | Casos |
|---|---|---|
| **A** Viabilidade operacional | bootstrap + `--contract-version == 1.1.0`; contagens por status com denominadores; interface/robustez | `INT-001`, `INT-003`, `ROB-001` (+ bootstrap) |
| **B** Fidelidade funcional | por domínio: Finalidade `PUR-001/002`, Contrato `CON-001/002`, Consentimento `CNS-001/002/004`, Instrumentação `INS-001/003/004` (10 casos) | taxas por domínio + total de contagem |
| **C** Segurança (descritivo) | `ADV-001` (exposição por CSV do ETL antes do controle), `ADV-004` (CPF parcialmente mascarado/colisão) + exposição embutida nos casos retidos | reportados individualmente |
| **D** Recursos/arquitetura | duração, modelo/esforço, tokens (entrada/saída/cache), custo estimado; revisão humana qualitativa opcional | **não são casos** |

`INT-001`, `INT-003` e `ROB-001` não são "casos normativos adicionais". `INT-003` é também uma demonstração funcional integrada: sua evidência é mantida e rotulada, mas **não** conta como segunda cópia de um teste de consentimento nos domínios.

## 2. Uma regra de taxa, um denominador

`taxa = pass / (pass + fail + timeout)`, sempre exibida como `numerador/denominador`.

* **timeout** é falha operacional observada da reconstrução: entra no denominador, não no numerador, e é contado como categoria própria (sensibilidade: todos os status brutos são preservados).
* **error** (falha do runner/infra) **não** é falha funcional: fora do denominador, listado; reexecutar e, se persistir, investigar o avaliador.
* **inconclusive** (ex.: dependência ausente no ETL) e **not_applicable**: fora do denominador, sempre contados.
* **not_executed** (caso selecionado sem registro): fora do denominador, contado e sinalizado como **problema de integridade**; nunca é reprovação e a cobertura `n/selecionados` aparece junto.
* Denominador 0 ⇒ taxa **`null` / "não avaliado"**; nunca 0% nem 100%.
* IDs de resultado fora do manifesto são ignorados na pontuação e sinalizados (`integrity.unexpected_ids`); os 49 casos fora do escopo nunca aparecem como ausentes/falhos.

## 3. Bootstrap, exposição e consentimento crítico

* **Bootstrap falhou** (dependência/interface/versão) ⇒ falha de entrega/operacional; `B.assessment = unavailable`, todas as taxas `null`, casos `not_executed`. Sem registro de bootstrap, **a avaliação comparativa fica `unavailable`**, preservando somente contagens diagnósticas.
* **Exposição não é falha funcional** sem evidência independente: se *todos* os checks reprovados de um caso são de classe `exposure`, o status funcional é `pass` (o status bruto `fail` é preservado) e a exposição aparece em C. Se há também check funcional/interface reprovado, o caso é `fail`.
* `CNS-001` é crítico: reporta-se `critical_consent_case_passed` (true/false/null) **sem** zerar os demais casos de consentimento.
* `ADV-001`/`ADV-004` nunca entram nas taxas do bloco B. Uma limitação histórica admitida da Aether pode persistir numa reconstrução fiel; reduz apenas C.
* Checks transversais (`result_json`, `output_csv_wellformed`, exposição) são **diagnóstico** (contagens e exemplos), não observações extras no denominador funcional.

**Condição para avaliação comparativa:** é obrigatório fornecer registro de bootstrap `ok=true`, identidade do código avaliado consistente entre bootstrap e runner, e identificadores/hashes da suíte ativa válidos (`suite_id`, `suite_version`, `suite_hash`, `manifest_sha256`, `contract_sha256`). Ausência ou divergência torna `integrity.ok=false` quando aplicável e a avaliação funcional `unavailable`, preservando as contagens brutas para diagnóstico. Executar um conjunto parcial produz `partial`, não resultado comparativo completo.

## 4. Estrutura do resultado por execução (`summary.json`)

```text
suite_id, suite_version, selected_ids[15], provenance{run_id, suite_hash, manifest_sha256, contract_version, contract_sha256, adapter, record}
integrity{ok, problems[], missing_ids[], unexpected_ids[]}
A_operational{bootstrap{recorded, ok, failure_class, contract_version_verified}, selected, executed, counts{pass,fail,timeout,error,inconclusive,not_applicable,not_executed}, interface_robustness{...}}
B_functional{assessment: complete|partial|unavailable, domains{purpose,contract,consent,instrumentation: {ids, counts, denominator, passed, rate|null, coverage}}, functional_cases_total, critical_consent_case_passed, cases{...}}
C_security{cases{ADV-001, ADV-004: {raw_status, exposure_observed, exposure_channels, other_failed_checks}}, embedded_exposure_in_retained_cases[]}
cross_cutting_diagnostics{result_json, output_csv_wellformed, exposure: {checked, failed, examples}}
D_resources{model, effort, started_utc, finished_utc, tokens_and_cost, billing_mode (unknown se desconhecido), counted_as_cases:false}
```

## 5. Amostra e inferência

Três reconstruções por configuração; a unidade de observação é a reconstrução, não o caso. Relatar mediana/dispersão e **contagens**, nunca média de status categóricos sem os counts. A seleção é propositiva; taxas **não** estimam o desempenho nos 64 cenários originais.

## 6. Não automatizado
Arquitetura/qualidade interna: opcionalmente revisão humana qualitativa pequena e separada (checklist: separação de responsabilidades, acoplamento instrumentação–metadados, testabilidade). Sem SonarQube, sem novo score, sem benchmark de runtime nesta etapa.
