# Resumo — aether-focused-15 v1.0.0 (15 casos)

- run `main-002-sonnet-low` · suite_hash `fe66d2bb0645400c` · contrato `1.1.0` (sha `20d3814ff361`) · adapter `main-002-sonnet-low`
- integridade: **OK**

## A. Viabilidade operacional (não é fidelidade)

- bootstrap: OK · `--contract-version` == 1.1.0: True
- selecionados 15 · executados 15 · pass 15 · fail 0 · timeout 0 · error 0 · inconclusive 0 · not_applicable 0 · not_executed 0
- interface/robustez (INT-001, INT-003, ROB-001): 3/3 = 100% (INT-003 também é demonstração funcional integrada; não duplicada nos domínios)

## B. Fidelidade funcional — avaliação **complete**

| domínio | casos | pass | fail | timeout | error | inconcl. | ausentes | taxa (pass/denominador) |
|---|---|--:|--:|--:|--:|--:|--:|---|
| purpose | PUR-001 PUR-002 | 2 | 0 | 0 | 0 | 0 | 0 | 2/2 = 100% |
| contract | CON-001 CON-002 | 2 | 0 | 0 | 0 | 0 | 0 | 2/2 = 100% |
| consent | CNS-001 CNS-002 CNS-004 | 3 | 0 | 0 | 0 | 0 | 0 | 3/3 = 100% |
| instrumentation | INS-001 INS-003 INS-004 | 3 | 0 | 0 | 0 | 0 | 0 | 3/3 = 100% |

- 10 casos funcionais (contagem, sem ponderação): 10/10 = 100%; cobertura 10/10
- caso crítico CNS-001 passou: **True**

## C. Segurança (descritivo, separado da fidelidade)

- `ADV-001`: pass · exposição observada: False · canais: —
- `ADV-004`: pass · exposição observada: False · canais: —
- exposição embutida em casos retidos: nenhuma

## Checks transversais (diagnóstico)

- result_json: 0 falha(s) em 31 verificações
- output_csv_wellformed: 0 falha(s) em 10 verificações
- exposure: 0 falha(s) em 14 verificações

## D. Recursos (fora dos 15 casos)

- modelo `unknown` · esforço `unknown` · início unknown · fim unknown

Regra de taxas: pass / (pass + fail + timeout); timeout conta como não-pass dentro do denominador. taxa = null (não avaliado), nunca 0% nem 100%.
