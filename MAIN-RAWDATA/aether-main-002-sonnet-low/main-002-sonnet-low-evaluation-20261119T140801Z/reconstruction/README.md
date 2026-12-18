# Aether (reconstrução)

Instrumenta scripts ETL Python com um *shadow pipeline* que verifica finalidade → contrato → consentimento antes de liberar o dataframe final.

## Instalação (Python ≥ 3.11)
```bash
python -m venv .venv && . .venv/bin/activate
pip install pandas==3.1.1   # ou qualquer pandas >= 2
pip install .
python -m aether --contract-version   # 1.1.0
```
## Uso
```bash
python -m aether run --script etl.py --dataframe df --purpose pesquisa --contract 12345 \
  --identifier cpf --metadata metadata.json --output out/result.csv --result out/result.json \
  [--dataset DS1] [--as-of 2025-06-30]
python -m aether instrument --script etl.py --dataframe df   # extra: imprime o script instrumentado
```
Saídas: exit 0 (ok), 2 (uso/metadados inválidos), 3 (bloqueio: finalidade/contrato/dataset), 4 (falha operacional). Ver `Instructions/05-technical-documentation.md`.

## Testes
```bash
python -m unittest discover -s tests
```
