---
name: ml-tabular-espacial
description: Desenhe e valide modelos de aprendizado de máquina com dados tabulares e espaciais, incluindo regressão, classificação e tipologias municipais.
---

# Modelagem municipal e generalização

Defina o uso pretendido. Estimar uma área cercada por observações, transferir para outra região e prever um Censo futuro exigem partições diferentes. Liste atributos disponíveis na data de uso e guarde uma tabela de códigos, anos, blocos e partições.

## Predição

1. Separe os blocos externos antes do pré-processamento. Para transferência territorial use regiões contíguas ou grupos geográficos e meça a distância entre treino e teste. Considere uma faixa de exclusão na escala da dependência. Para previsão futura use cortes cronológicos. Evite que a mesma unidade reapareça nos dois lados quando o objetivo é generalizar para novos municípios.
2. Audite vazamento. Ao prever `pc_umb`, exclua o numerador contemporâneo, transformações do alvo e combinações que o recuperem por diferença. Audite classes, rankings, subtotais e rótulos LISA calculados no conjunto inteiro. Uma defasagem do alvo só é válida com vizinhos observáveis no cenário de uso. Recalcule-a em cada partição e exclua valores retidos.
3. Ajuste imputação, escala, codificação, seleção de atributos e hiperparâmetros somente no treino, com validação interna coerente com os blocos externos. Compare com média ou mediana do treino e uma referência linear ou logística. Use os mesmos blocos para todos os modelos.
4. Para percentuais, reporte erro absoluto médio em pontos percentuais por bloco e geral. Para classificação, confira suporte por classe, matriz de confusão e métrica adequada ao desequilíbrio. Mapeie erros fora da amostra, verifique dependência espacial residual e mostre a variação entre blocos. Registre sementes e índices para repetir a avaliação.

## Tipologias sem alvo

Escolha grupos mutuamente exclusivos e explicite como escala, zeros e composição afetam a distância. Compare perfis com e sem restrição de contiguidade. Verifique estabilidade sob reamostragem de blocos e escolhas de distância ou número de grupos. Relate perfis, tamanhos e fragmentação geográfica. Uma tipologia de perfis semelhantes responde a uma pergunta distinta da significância local de Moran.
