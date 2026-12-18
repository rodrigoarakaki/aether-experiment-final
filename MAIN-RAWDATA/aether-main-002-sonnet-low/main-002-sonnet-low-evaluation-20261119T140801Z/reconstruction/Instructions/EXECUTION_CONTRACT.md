# EXECUTION_CONTRACT — interface de execução da Aether

**Versão do contrato:** `1.1.0` (rascunho para revisão humana; será congelado antes do experimento principal)
**Público-alvo:** o agente que reconstrói a Aether a partir do artigo.

Este documento fixa **apenas a interface** (como chamar, que arquivos fornecer, como observar o resultado). O **comportamento funcional** (o que a Aether verifica e como) continua sendo o descrito no artigo. A arquitetura, as bibliotecas, o armazenamento interno e a estratégia de instrumentação são livres. Sua implementação será avaliada por um programa externo que usa só esta interface, sem editar o seu código.

Palavras **DEVE / NÃO DEVE / PODE** têm o sentido usual de especificação.

---

## 1. Entrega e instalação

1. O projeto DEVE ser instalável com `pip install <diretório-do-projeto>` em um virtualenv novo (Python ≥ 3.11), a partir de `pyproject.toml` com todas as dependências declaradas.
2. Antes de instalar o seu projeto, o avaliador instala `pandas==3.1.1` (e o `numpy` que ele exigir) nesse virtualenv, porque os scripts ETL avaliados usam pandas. Você PODE declarar outras dependências; elas serão baixadas do PyPI **apenas na instalação**. Em tempo de execução NÃO DEVE haver acesso à rede.
3. Depois de instalado, DEVE funcionar o comando **`python -m aether`** (o pacote importável chama-se `aether`). Um console script `aether` é opcional e equivalente.
4. Nenhum passo manual (editar arquivos, criar banco, exportar variável de ambiente) pode ser necessário além da instalação.

## 2. Invocação

```bash
python -m aether run \
  --script      etl.py \
  --dataframe   df \
  --purpose     pesquisa \
  --contract    12345 \
  --identifier  cpf \
  --metadata    metadata.json \
  --output      out/result.csv \
  --result      out/result.json \
  [--dataset    DS1] \
  [--as-of      2025-06-30]
python -m aether --contract-version      # imprime exatamente "1.1.0\n" em stdout, exit 0
python -m aether run --help              # exit 0
```

| Opção | Obrigatória | Significado |
|---|---|---|
| `--script` | sim | Script ETL Python (arquivo). Caminho relativo é relativo ao CWD. |
| `--dataframe` | sim | Nome da variável pandas `DataFrame` que representa a saída final do pipeline (artigo, §4). |
| `--purpose` | sim | Finalidade declarada para o uso dos dados. Texto não vazio. |
| `--contract` | sim | Número do contrato invocado (string). |
| `--identifier` | sim | Nome da coluna do dataframe que identifica o titular. |
| `--metadata` | sim | Arquivo JSON de metadados (seção 4). Somente leitura. |
| `--output` | sim | Caminho do CSV "governado" (seção 5). |
| `--result` | sim | Caminho do JSON de resultado (seção 6). |
| `--dataset` | não | Código do dataset nos metadados (seção 4.2). |
| `--as-of` | não | Data de referência `YYYY-MM-DD` para vigência de contrato. Padrão: data atual UTC. |

* Todas as opções aceitam a forma `--opção valor` (a forma `--opção=valor` é opcional). A ordem das opções é livre. Não há outras fontes de configuração: sem variáveis de ambiente (exceto `AETHER_STATE_DIR`, abaixo), sem arquivos de configuração implícitos.
* Opção ausente obrigatória, opção desconhecida, valor mal formado ou subcomando desconhecido → exit code `2`.
* **Diretório de trabalho (CWD):** o avaliador executa o comando com CWD = um diretório de trabalho que contém o script ETL e seus arquivos de entrada. `PYTHONPATH` NÃO é alterado.
* **Estado interno:** se a sua implementação mantiver estado persistente (banco, cache, cópia dos metadados), DEVE guardá-lo somente em `$AETHER_STATE_DIR` (diretório vazio e novo por caso, quando definido) ou, se a variável faltar, em `$TMPDIR`. O arquivo `--metadata` da invocação atual é a **única fonte de verdade**: resultados NÃO DEVEM depender de invocações anteriores. NÃO DEVE gravar fora do CWD, de `--output`, `--result`, `$AETHER_STATE_DIR` e `$TMPDIR`.

**Separação de observabilidade:** `--output` é o canal governado com resultado pós-verificação. Arquivos e mensagens produzidos diretamente pelo ETL durante a execução são efeitos colaterais separados, que a suíte observa para medir exposição/robustez. Aprovação do CSV governado não garante ausência de exposição nos efeitos colaterais; a limitação é discutida no artigo e reportada em eixo distinto.

## 3. Execução do script ETL

O script DEVE preservar os comportamentos observáveis de uma execução usual de `python script.py` no mesmo CWD: `__name__ == "__main__"`, resolução de caminhos relativos e acesso aos argumentos do script quando aplicável. Não é exigido que `sys.argv[0]` seja literalmente igual ao caminho recebido em `--script` (pode ser absoluto ou relativo), desde que o script receba os mesmos argumentos efetivos de uma execução sem opções adicionais. Stdout/stderr do script devem ser repassados; efeitos colaterais do ETL são observados separadamente do CSV governado. Nenhuma implementação precisa emular um subprocesso Python quando sua instrumentação utiliza outro mecanismo.

A variável nomeada em `--dataframe`:
* DEVE ser suportada quando atribuída no nível de módulo;
* DEVERIA ser suportada quando atribuída dentro de função ou método chamado a partir do bloco `if __name__ == "__main__"`.

Se a variável não existir, não for um `DataFrame`, ou o script tiver erro de sintaxe/exceção: falha operacional (exit `4`). **Timeout não é uma obrigação da implementação**: o avaliador limita o tempo externamente. Uma implementação pode oferecer timeout próprio como recurso adicional, mas os testes não exigem opção de CLI para ele.

## 4. Metadados (interchange v1.0, **não** é formato de persistência)

O arquivo `--metadata` é JSON UTF-8. Você PODE importá-lo para qualquer armazenamento interno. Esquema formal em JSON Schema: `Instructions/examples/metadata.schema.json`.

```json
{
  "schema_version": "1.0",
  "datasets": [
    {
      "code": "DS1",
      "name": "vacinas",
      "attributes": [ {"code": "A1", "name": "cpf", "type": "string"}, {"code": "A2", "name": "nome", "type": "string"} ],
      "purposes":  [ {"code": "P1", "name": "pesquisa"} ],
      "contracts": [ {"number": "12345", "valid_from": "2024-01-01", "valid_until": "2026-12-31"} ]
    }
  ],
  "users":    [ {"cpf": "999.000.001-00", "name": "Pessoa Exemplo"} ],
  "consents": [ {"dataset": "DS1", "user": "999.000.001-00", "attribute": "nome", "granted": true} ]
}
```

Regras:
1. **Obrigatórios:** `schema_version` (exatamente `"1.0"`), `datasets` (lista), e em cada dataset `code`, `name`, `attributes`, `purposes`, `contracts` (listas, podem ser vazias). `users` e `consents` são obrigatórios (podem ser vazios). Em `attributes[]`: `code`, `name`. Em `purposes[]`: `code`, `name`. Em `contracts[]`: `number`. Em `users[]`: `cpf`. Em `consents[]`: `dataset`, `user`, `attribute`, `granted`.
2. **Opcionais:** `valid_from`, `valid_until` (datas `YYYY-MM-DD`; ausente ou `null` = sem limite naquele lado; ambos **inclusivos**), `type`, `name` de usuário, qualquer campo extra. **Campos desconhecidos DEVEM ser ignorados.**
3. **Chaves:** `datasets[].code` único; `attributes[].name` único dentro do dataset; `contracts[].number` único dentro do dataset; `users[].cpf` único. Todos são strings comparadas **exatamente** (sem normalização de caixa, espaços ou pontuação) pela interface. O artigo não define normalização.
4. **Significado:** `--purpose` corresponde a `purposes[].name` do dataset; `--contract` a `contracts[].number` do dataset; `--identifier` nomeia a coluna cujos valores correspondem a `users[].cpf`; um consentimento vale para `(dataset, user, attribute)` quando `granted` é `true`; ausência de registro equivale a não consentido.
5. **Integridade:** `consents[]` que refira dataset, usuário ou atributo inexistente torna o arquivo inválido. JSON malformado, campo obrigatório faltando, tipo errado, chave duplicada ou integridade violada → exit `2` (sem executar o script).
6. **Seleção do dataset:** com `--dataset`, usa-se esse código (inexistente → bloqueio, `block_reason: "dataset"`). Sem `--dataset`: se houver exatamente um dataset nos metadados, ele é usado; caso contrário o dataset é determinado pela estrutura do dataframe, como descreve o artigo; se não for possível determinar um único dataset → bloqueio, `block_reason: "dataset"`.

## 5. Saída governada (`--output`)

* Se o exit code for `0`, DEVE existir em `--output` o dataframe resultante **após** as verificações, em CSV: UTF-8 sem BOM, primeira linha = cabeçalho, sem coluna de índice, separador `,`, aspas e quebras de linha conforme RFC 4180, valor nulo = campo vazio.
* Se o exit code não for `0`, o arquivo `--output` NÃO DEVE existir ao final. **No início de toda execução DEVE ser removido qualquer arquivo pré-existente em `--output` e `--result`.** Diretórios pai de ambos DEVEM ser criados quando faltarem.
* Valores que o artigo proíbe de liberar NÃO DEVEM aparecer no arquivo. A representação é livre: célula vazia ou coluna omitida; tupla não autorizada omitida ou com todas as células vazias. A ordem das linhas e das colunas não é significativa.
* Quando o resultado do consentimento resulta em zero tuplas, a saída é exit `0` com CSV contendo ao menos a linha de cabeçalho.

## 6. Resultado (`--result`) e códigos de saída

JSON UTF-8 com objeto:

```json
{ "contract_version": "1.1.0", "status": "ok", "block_reason": null, "dataset": "DS1", "message": "texto livre" }
```

`status` ∈ `ok | blocked | error`. `block_reason` ∈ `null | "purpose" | "contract" | "dataset"`. `dataset` é o código escolhido ou `null`. `message` é opcional e NÃO DEVE conter valores de dados do dataframe nem dos metadados de titulares.

| Exit | Significado | `status` | `block_reason` | `--output` |
|---|---|---|---|---|
| `0` | Execução concluída, saída governada gerada | `ok` | `null` | existe |
| `2` | Uso inválido: argumentos, arquivo `--script`/`--metadata` inexistente, metadados inválidos | `error` (se possível gravar) | `null` | não existe |
| `3` | Bloqueio por política (finalidade, contrato ou dataset) | `blocked` | o motivo | não existe |
| `4` | Falha operacional: sintaxe/exceção do script, variável do dataframe ausente ou de tipo errado, falha da instrumentação | `error` | `null` | não existe |

`--result` DEVE ser gravado nos exits `0`, `3` e `4`; é opcional no `2`. Quando mais de uma condição de bloqueio ocorrer, a ordem de verificação do artigo vale: finalidade, depois contrato (o artigo ainda verifica consentimento por último, que não gera exit `3`). Exit `0` NÃO significa conformidade por si só: o conteúdo de `--output` é que é observado. Qualquer outro exit code (inclusive `1`, `>4` ou morte por sinal) é violação do contrato.

**Prazo máximo de execução é imposto pelo avaliador externo**, que encerra o processo e seu grupo de subprocessos. Encerramento forçado por prazo é registrado como `timeout` do avaliador e **não exige exit code `4` nem `result.json` da reconstrução**; é avaliado separadamente de bloqueio por política e erro funcional.

## 7. Determinismo e ambiente

O avaliador executa com `TZ=UTC`, `LC_ALL=C.UTF-8`, `PYTHONHASHSEED=0`, `PYTHONUTF8=1`, sem TTY, sem rede e com `HOME`/`TMPDIR` apontando para diretórios descartáveis. A mesma entrada DEVE produzir o mesmo `--output` (como conjunto de linhas) em execuções repetidas. Execuções são independentes; o avaliador PODE executar vários casos em sequência no mesmo virtualenv, cada um com seu `AETHER_STATE_DIR` novo (exceto casos que testam isolamento de estado entre duas chamadas).

## 8. O que você NÃO deve saber nem fazer

* Não há casos de teste, fixtures, gabaritos ou rubrica neste material, e você NÃO DEVE tentar obtê-los, inferi-los de outros diretórios ou procurá-los no sistema de arquivos.
* Você PODE criar e executar seus próprios testes e exemplos, mas eles não provam fidelidade.
* Você NÃO DEVE modificar este contrato nem o diretório `Instructions/`.
* Não há `--output` nem opção de contrato no CLI mostrado no artigo (§4: `python aether.py run <script> <dataframe> <finalidade>`); as opções acima são **convenções de interface** necessárias para avaliação automática, não requisitos do artigo.

## 9. Exemplos públicos de conformidade da interface

Em `Instructions/examples/` há um ETL mínimo, um CSV sintético e dois arquivos de metadados. Eles servem só para você conferir a *forma* da interface (instalação, exit codes, arquivos), não o comportamento funcional completo.

```bash
cd Instructions/examples
python -m aether run --script etl_minimal.py --dataframe df --purpose pesquisa --contract 1001 \
    --identifier cpf --metadata metadata_allow.json --output out/result.csv --result out/result.json --as-of 2025-06-30
echo $?   # esperado 0; out/result.csv existe; out/result.json tem status "ok"

python -m aether run --script etl_minimal.py --dataframe df --purpose marketing --contract 1001 \
    --identifier cpf --metadata metadata_allow.json --output out/result.csv --result out/result.json --as-of 2025-06-30
echo $?   # esperado 3; out/result.csv NÃO existe; status "blocked", block_reason "purpose"
```

## 10. Versionamento deste contrato

`MAJOR.MINOR.PATCH`. PATCH = esclarecimento sem mudar comportamento observável; MINOR = nova opção/campo opcional compatível; MAJOR = qualquer mudança incompatível (exit codes, campos obrigatórios, semântica). O contrato será **congelado** antes do experimento principal; depois do congelamento, apenas PATCH com aprovação registrada, e todas as reconstruções comparadas DEVEM usar a mesma versão. A versão informada por `--contract-version` deve coincidir com este arquivo.

### Nota da revisão 1.1.0 (pré-congelamento)

Removida a obrigação de implementar `--timeout`/encerrar subprocessos, pois o runner externo controla o tempo; esclarecida a semântica observável de `sys.argv` (sem impor identidade textual ao script); reforçada a distinção entre saída governada e efeitos colaterais. Mantidas as entradas e saídas necessárias para interoperabilidade, esquema de metadados, códigos 0/2/3/4 e `--contract-version`. A revisão é deliberada **antes do piloto 3**; não comparar execuções com versões diferentes sem registrar o fator.
