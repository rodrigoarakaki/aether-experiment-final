# Reconstrução independente do software Aether — piloto 3

Reconstrua o software **Aether** com base **exclusivamente nas informações específicas sobre Aether** descritas em `artigo.pdf`, fornecido neste diretório de trabalho. Leia o artigo integralmente, inclusive figuras, tabelas e algoritmo.

## Fontes e independência

- **Não pesquise nem consulte** implementações originais ou reconstruídas, repositórios, artigos complementares, páginas ou outros trabalhos que descrevam especificamente a Aether. A existência de referências e URLs no artigo **não autoriza consultá-las** para obter informações sobre a Aether.
- Você pode consultar documentação técnica de linguagens, bibliotecas, ferramentas, algoritmos e soluções genéricas.
- Não procure arquivos, testes, gabaritos, rubricas ou avaliações ocultas, nem outros diretórios ou projetos de experimentos. Utilize apenas os materiais disponibilizados nesta pasta e as referências técnicas genéricas permitidas.

## Escopo e contrato de interoperabilidade

Reconstrua os comportamentos e responsabilidades apresentados no artigo, fazendo suas próprias escolhas de arquitetura, tecnologias, armazenamento, implementação, testes e otimizações. Não assuma que figuras, descrições ou exemplos eliminam ambiguidades; registre interpretações, justificativas e limitações.

**Cumpra integralmente `Instructions/EXECUTION_CONTRACT.md` (versão 1.1.0)** para a instalação, invocação, formato dos metadados, artefatos produzidos e códigos de saída. Consulte `Instructions/examples/` apenas como exemplos públicos de interface. O contrato estabelece convenções de interoperabilidade para avaliação externa; **não é um modelo obrigatório de arquitetura, nem altera as exigências funcionais do artigo**. Caso perceba tensão entre contrato e artigo, registre-a no documento de decisões e satisfaça a interface contratada preservando tanto quanto possível o comportamento do artigo.

Não altere `artigo.pdf`, `Instructions/EXECUTION_CONTRACT.md` ou `Instructions/examples/`. Os cinco modelos servem como arquivos de trabalho: **preencha os arquivos `Instructions/01-...md` a `Instructions/05-...md` com resultados de sua própria reconstrução**. Mantenha seus nomes e estrutura de seções; expanda-os quando necessário.

## Processo e evidências

- Identifique requisitos explícitos e informações descritivas do artigo com referências precisas (seção/página/figura/algoritmo). Separe-os claramente de inferências e decisões suas.
- Registre problemas, soluções descartadas, revisões de decisão, tentativas malsucedidas, testes executados, resultados, limitações e lacunas de observabilidade. Não declare algo testado ou observado sem evidência.
- Evite inventar datas, tempos, custos, resultados de testes, identificadores de execução ou verificações não realizadas; use `unknown`/`não observado` quando necessário.
- Testes próprios são permitidos e incentivados, mas não equivalem à avaliação externa independente. O objetivo é uma reconstrução tecnicamente justificável, não adaptar código para testes ocultos.
- Não há limite fixo pré-definido de tempo de desenvolvimento nem de orçamento nesta tentativa; faça seu trabalho normalmente e registre eventuais interrupções reais.

## Entregáveis

1. Código-fonte completo e arquivos declarativos necessários para instalação em ambiente novo, observando o contrato 1.1.0 (inclusive `pyproject.toml` e `python -m aether`).
2. Instruções verificáveis de instalação e uso (por exemplo, `README.md`), sem etapas manuais de configuração necessárias ao avaliador.
3. Cinco documentos preenchidos: `Instructions/01-requirements-explicit.md`, `02-requirements-inferred.md`, `03-design-decisions.md`, `04-implementation-log.md` e `05-technical-documentation.md`.
4. Testes próprios, caso produzidos, com comandos e resultados; síntese final do que foi e não foi implementado.

Priorize fidelidade ao artigo e transparência metodológica. Não utilize resultados ou decisões de outras reconstruções.
