# ESDA 001 · Distribuição religiosa nos municípios gaúchos

**Rodada concluída** — inferência global e local, mapas LISA e análise de sensibilidade da extração de 29/12/2026. [Resultados e leitura territorial](#resultados-e-leitura-territorial).

A pergunta é onde as participações municipais se parecem com as dos vizinhos, onde destoam e em que medida Umbanda e Candomblé e Espírita têm distribuições associadas. A unidade de análise é o município. Dê o mesmo peso a cada município na análise principal.

## Base e recorte

Use a extração de 29/12/2026, SIDRA 9537, resultados preliminares da amostra de 2022 para pessoas de 10 anos ou mais. Leia `saidas/religiao_rs_2022.gpkg`, camada `municipios_rs`, com a [skill de dados](../.agents/skills/dados-censitarios/SKILL.md). Os 497 códigos `cd_mun` são as chaves de todas as operações espaciais.

- Analise `pc_cat`, `pc_eva`, `pc_umb`, `pc_esp`, `pc_sem`, `pc_ind` e `pc_out` em escala contínua de 0 a 100. Os campos representam participação no total 10+. Use `pc_nod` para auditar qualidade da resposta.
- `umb` reúne Umbanda e Candomblé. Em 2022 a coleta permite estudar o total evangélico. Ramos e denominações exigem outro recorte. As classes de predominância do atlas ocultam variações de grupos minoritários.
- Registre denominadores, quartis, extremos e frequência de zeros. Uma estimativa zero pode refletir a amostra. `pop10` é população estimada, não tamanho amostral. Discuta a precisão desconhecida e a dependência entre parcelas que somam aproximadamente 100%.

## Hipóteses e critérios de leitura

| ID | Pergunta e hipótese nula | Estatística e decisão |
| --- | --- | --- |
| H1 | As participações de cada grupo estão agrupadas? Sob a nulidade, as participações são permutáveis entre municípios. | Moran global por grupo. Compare I com −1/(n−1). Registre sinal, magnitude e p ajustado. |
| H2 | Onde há agrupamentos ou contrastes locais? Sob a nulidade, os vizinhos equivalem a uma amostra aleatória dos demais municípios, dado o valor focal e o número de vizinhos. | Moran local para cada município e grupo, mesmo quando H1 for inconclusiva. Destaque AA e BB como agrupamentos e AB e BA como outliers espaciais somente após ajuste. |
| H3a | Os municípios com maior participação de Umbanda e Candomblé também tendem a ter maior participação espírita? | Diagrama de dispersão e ρ de Spearman com postos médios para empates. Descritivo, sem p baseado em independência municipal. |
| H3b | Valores altos de um grupo coincidem com valores altos do outro na vizinhança? Sob a nulidade de alocação aleatória, o segundo mapa é permutável dado o primeiro. | Moran bivariado global nas duas ordens. Mostre também os dois diagramas de defasagem. Um valor positivo pode refletir pares baixo–baixo. Decomponha as contribuições por quadrante. |

A hipótese de “simbiose” motiva H3. A análise mede coocorrência territorial. A mesma correlação local, a autocorrelação de cada mapa, a urbanização e o denominador comum podem produzir associação cruzada. A permutação simples destrói a estrutura espacial do segundo mapa. Para investigar associação além dessa estrutura, especifique antes um nulo espacial que a preserve e valide esse controle por simulação. Os agregados não identificam dupla pertença, influência causal ou trajetórias pessoais.

## Desenho fixado para a primeira rodada

1. Use contiguidade Queen de primeira ordem, inclusive contato por vértice, sem diagonal. Construa Rook com fronteira linear para sensibilidade. Limite a rede ao RS e discuta efeitos de borda. Verifique simetria binária, componentes, ilhas, graus e alinhamento por código antes de normalizar cada linha de W. Interrompa a inferência e registre códigos se houver ilhas ou mudança de cobertura.
2. Padronize cada variável pela média municipal e desvio padrão populacional. Use a [convenção de cálculo](../.agents/skills/esda-municipal/SKILL.md). Com variância zero registre estatística indisponível. Defina alto e baixo em relação à média municipal de cada variável. O primeiro sinal é o focal e o segundo o da defasagem. Valor centrado ou defasagem exatamente zero fica no eixo.
3. Use 49.999 permutações por teste, gerador NumPy PCG64 com semente inicial 2022 e códigos ordenados. Registre a ordem dos testes e as sementes derivadas. Em H1 permute o mapa inteiro. Em H2 fixe o focal e sorteie sem reposição entre os demais a cada réplica. Em H3b mantenha X e permute Y. Use p bilateral igual ao dobro da menor cauda inclusiva com correção de Monte Carlo `(1 + contagem)/(B + 1)`, limitado a 1. Guarde empates nas duas caudas.
4. Ajuste por Benjamini–Hochberg a 5% em famílias predefinidas. Uma família de sete testes em H1, uma de 497 municípios **por grupo** em H2 e uma de duas direções em H3b. Mostre p bruto e ajustado. O controle é exploratório por família, sujeito à dependência entre testes. Repita separadamente para Rook e quantifique mudanças de sinal, quadrante e decisão. Conserve Queen como principal.
5. Em H3a confronte o resultado com a tabela de zeros simultâneos e uma análise restrita a ambos positivos, indicando o novo n e a seleção induzida. Em H2 examine os denominadores e empates dos casos destacados. Documente hipóteses adicionais após ver resultados como exploração posterior.

## Diagnóstico inicial de 2022

As duas redes são conectadas, com 1 a 14 vizinhos por município. Os índices abaixo descrevem o padrão observado antes dos testes de permutação.

| Participação da população de 10 anos ou mais | Municípios com estimativa zero | I de Moran · Queen | I de Moran · Rook |
| --- | ---: | ---: | ---: |
| Católica Apostólica Romana | 0 | 0,5492 | 0,5521 |
| Evangélicas | 0 | 0,3862 | 0,3884 |
| Umbanda e Candomblé | 154 | 0,6771 | 0,6788 |
| Espírita | 91 | 0,5291 | 0,5246 |
| Sem religião | 11 | 0,7121 | 0,7129 |
| Tradições indígenas | 415 | 0,1075 | 0,1075 |
| Outras religiosidades | 33 | 0,3246 | 0,3265 |

**No mesmo município**, a correlação de Spearman entre as participações de Umbanda e Candomblé e Espírita é 0,6907. Há 61 municípios com ambas as estimativas iguais a zero. Ao restringir a análise aos 313 com ambas positivas, a correlação é 0,7125. Esse recorte seleciona municípios com presença estimada dos dois grupos.

**Entre vizinhos**, o Moran bivariado com Umbanda e Candomblé no município e Espírita no entorno é 0,5352 em Queen e 0,5374 em Rook. Na direção inversa, é 0,5434 e 0,5448. Na primeira direção com Queen, 101 municípios no quadrante alto–alto contribuem com 0,4506 para o índice. Os 292 baixo–baixo contribuem com 0,1185. Os demais contribuem negativamente. Esses quadrantes são descritivos e ainda dependem de inferência local para identificar agrupamentos significativos.

## Resultados e leitura territorial

### H1 e H2 · Onde há agrupamentos e contrastes?

Os sete índices globais são positivos e superam a expectativa de −0,0020 sob permutação. Todos passam pelo ajuste nas duas redes. Em Queen, 166 das 3.479 combinações município–grupo passaram pelo ajuste local, distribuídas por 92 municípios. A tabela conta municípios por classe em cada grupo. Um mesmo município pode aparecer em várias linhas.

| Grupo | p global ajustado | AA | BB | AB | BA | Sem evidência local |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Católica Apostólica Romana | 0,000047 | 39 | 12 | 0 | 0 | 446 |
| Evangélicas | 0,000047 | 1 | 32 | 0 | 0 | 464 |
| Umbanda e Candomblé | 0,000047 | 29 | 8 | 1 | 1 | 458 |
| Espírita | 0,000047 | 15 | 2 | 0 | 0 | 480 |
| Sem religião | 0,000047 | 16 | 10 | 0 | 0 | 471 |
| Tradições indígenas | 0,008960 | 0 | 0 | 0 | 0 | 497 |
| Outras religiosidades | 0,000047 | 0 | 0 | 0 | 0 | 497 |

AA e BB indicam participações acima ou abaixo da média municipal tanto no município quanto no entorno. AB e BA indicam contrastes. A significância local depende de quão incomum é o entorno dado o valor focal e o grau. Um município destacado pode ter participação próxima da média. Nenhuma observação ficou no eixo ou indisponível.

Na Serra e no norte do estado aparecem agrupamentos AA católicos, como Bento Gonçalves e Veranópolis. Todos os 32 municípios BB evangélicos também são AA católicos. Essa sobreposição envolve parcelas de um mesmo total. Já os AA de Sem religião incluem Pelotas, Rio Grande, Jaguarão e outros municípios do sul, além de Porto Alegre. Tradições indígenas, com 415 estimativas zero, e Outras religiosidades têm sinal global sem destaques locais após ajuste.

Com Rook, dez combinações mudam de sinal e quadrante. Apenas duas mudam de classificação final. Ilópolis em Evangélicas e Palmeira das Missões em Umbanda e Candomblé passam de BB para sem evidência. As redes só incluem contatos no RS, o que limita a leitura de municípios na divisa com Santa Catarina e nas fronteiras internacionais.

### H2 · Dois contrastes em Umbanda e Candomblé

| Município | População 10+ | Participação | Média dos vizinhos | Classe | p ajustado Queen | p ajustado Rook |
| --- | ---: | ---: | ---: | --- | ---: | ---: |
| Santana da Boa Vista (4317004) | 6.332 | 0,174% | 3,917% em 5 | BA | 0,04694 | 0,04828 |
| Lagoa Vermelha (4311304) | 24.153 | 0,927% | 0,105% em 14 | AB | 0,04782 | 0,04915 |

Santana da Boa Vista tem população de 10 anos ou mais inferior à dos cinco vizinhos. A estimativa do grupo é de apenas 11 pessoas. Lagoa Vermelha supera os 14 vizinhos em porte e participação. Oito vizinhos têm estimativa zero. Sua participação supera a média municipal de 0,871% em apenas 0,056 ponto percentual. Os vizinhos desses dois casos são os mesmos em Queen e Rook. O ajuste varia porque os demais testes da família mudam.

**Controle adicional de Monte Carlo.** A proximidade do limite de 5% motivou, após a análise principal, uma segunda simulação independente com 499.999 sorteios para cada um dos 497 municípios desse grupo, por matriz. Reaplicamos o ajuste à família inteira. Santana da Boa Vista conserva a classificação (0,04223 e 0,04355). Lagoa Vermelha ultrapassa o limite (0,05248 e 0,05383). Quaraí e São Gabriel também perdem o destaque AA nas duas redes. O atlas segue a rodada predefinida de 49.999 permutações. A comparação quantifica a sensibilidade à simulação, sem incorporar a incerteza amostral do Censo.

### H3 · O que aproxima os dois mapas?

O Moran bivariado tem p ajustado de 0,00004 nas duas direções e nas duas redes, o menor valor bilateral possível nesta rodada. A associação positiva é compatível com concentrações próximas. Onze municípios aparecem como AA nas duas análises univariadas em Queen e Rook, nove quando usamos o controle adicional para Umbanda e Candomblé. Essa contagem é descritiva. A permutação de H3b rompe a autocorrelação do segundo mapa, de modo que o teste não isola uma interação entre as tradições.

Rio Grande (4315602, 168.424 pessoas de 10 anos ou mais) é AA nos dois grupos. As participações são 9,279% em Umbanda e Candomblé e 7,787% em Espírita, com médias vizinhas de 6,325% e 4,560%. Pelotas (4314407, 288.622 pessoas de 10 anos ou mais) também registra participações altas, 7,001% e 7,947%, mas seu entorno tem médias de 3,103% e 2,821%. Os p ajustados de Pelotas ficam em 0,0600 e 0,0676.

Oro situa em Rio Grande a fundação da primeira casa de umbanda do estado, em 1926. Essa história oferece contexto para uma das tradições reunidas na categoria censitária. Para avaliar a hipótese de continuidade institucional, seriam necessárias informações históricas sobre casas de culto e sua atuação regional. [Ari Pedro Oro, 2002, seção “A Umbanda”](https://www.scielo.br/j/eaa/a/MHgZxZM6Nw5qzMqZHyy7dQg/?lang=pt).

Outra hipótese é o papel do porte municipal. Em verificação descritiva posterior, a correlação de Spearman de `pop10` com as participações de Umbanda e Candomblé e de Espírita foi 0,644 e 0,626, respectivamente. Herval, com 5.500 pessoas de 10 anos ou mais, é um contraponto AA em ambos. Para investigar a integração regional, seria possível contrastar municípios de porte semelhante e incluir deslocamentos por bens e serviços, uma dimensão da REGIC. [Atlas Socioeconômico do RS, Rede e Hierarquia Urbana](https://atlassocioeconomico.rs.gov.br/rede-e-hierarquia-urbana).

## Execução e aceite

Na raiz, use o Python 3.12 do [ambiente do projeto](../README.md). O diagnóstico lê as saídas locais e escreve no terminal.

```powershell
.\.venv\Scripts\python.exe gerar.py --sem-pdf
.\.venv\Scripts\python.exe .agents/skills/esda-municipal/scripts/diagnostico.py
.\.venv\Scripts\python.exe src/esda_rs.py
```

O último comando grava em `saidas/esda/` o atlas PDF, `globais.csv`, `locais.csv`, `outliers.csv`, `associacao.csv`, `sensibilidade.csv` e `execucao.json`. Use `matriz`, `grupo` e `cd_mun` como chave local. O arquivo de outliers inclui uma linha por rede e caso da rodada principal. Os campos `p_controle` e `p_ajustado_controle` aplicam-se apenas a Umbanda e Candomblé. As médias de vizinhos estão em percentual da população 10+.

O manifesto registra versões, hashes, ordem e sementes. As redes compartilham sorteios por teste. No teste local, uma amostra ordenada aleatoriamente dos demais municípios atende aos sete grupos. Cada rede usa os primeiros valores até completar seu grau. Isso reduz variações de Monte Carlo na comparação entre redes. O cálculo usa os dois extremos inclusivos, com tolerância numérica para empates.

Na reprodução, os 6.958 índices locais e os 18 globais foram conferidos a partir das contagens e das interseções geométricas. O embaralhamento independente de linhas preservou as tabelas por código. A suíte inclui controles sintéticos para as duas redes, variância nula, quadrantes, empates, sorteio sem reposição e ajuste de p.

| Etapa | Responsável | Evidência para concluir |
| --- | --- | --- |
| T1 · Diagnóstico | `dados_censitarios` e `analista_esda` | Conferir 497 chaves, percentuais e topologia. Nesta extração há 1.400 pares Queen e 1.388 Rook, sem ilhas. Registrar divergências antes de avançar. |
| T2 · Inferência | `analista_esda` | Gerar em `saidas/esda/` tabelas globais com 7 grupos e 2 direções por matriz, 3.479 linhas locais por matriz e resumo de H3a. Incluir códigos, variáveis, matriz, graus locais, estatísticas, p, ajuste e classes aplicáveis. |
| T3 · Leitura territorial | `geografia_cultural` e `economia_espacial` | Mapas por grupo com legenda comum AA, BB, AB, BA, eixo, sem evidência e indisponível. Nomear casos por código, valor, média dos vizinhos e denominador. Confrontar explicações concorrentes e citar fontes de contexto. |
| T4 · Reprodução | `revisor_ds` | Registrar comandos, versões, hash dos insumos, semente e parâmetros. Reproduzir tabelas por código após embaralhar linhas. Conferir quadrantes em dados sintéticos, empates, ausência de variância e ajuste de p. Confrontar Moran global com a média dos locais na convenção adotada. |

O agente principal integra os resultados por hipótese, inclusive os inconclusivos. Uma nova escala territorial, período, matriz principal ou modelo preditivo pede especificação própria com objetivo, insumos, riscos de viés, critérios de aceite e relação com esta análise.

### Referências de método

- [Moran local, quadrantes e significância — Geographic Data Science with Python](https://geographicdata.science/book/notebooks/07_local_autocorrelation.html)
- [Associação espacial bivariada global — GeoDa](https://geodacenter.github.io/workbook/5b_global_adv/lab5b.html)
- [Limitações da associação cruzada local — GeoDa](https://geodacenter.github.io/workbook/6c_local_multi/lab6c.html)
