# ESDA 001 · Distribuição religiosa nos municípios gaúchos

**Fase atual** — especificação e diagnóstico descritivo. A inferência por permutação, os mapas LISA e a interpretação regional são entregas da próxima etapa.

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

## Execução e aceite

Na raiz, use o Python 3.12 do [ambiente do projeto](../README.md). O diagnóstico lê as saídas locais e escreve no terminal.

```powershell
.\.venv\Scripts\python.exe gerar.py --sem-pdf
.\.venv\Scripts\python.exe .agents/skills/esda-municipal/scripts/diagnostico.py
```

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
