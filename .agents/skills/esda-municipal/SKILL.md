---
name: esda-municipal
description: Analise pesos Queen e Rook, Moran global, Moran local (LISA), outliers espaciais e associação bivariada entre participações municipais.
---

# Autocorrelação e associação espacial

Para o RS em 2022, siga a [especificação 001](../../../specs/001-esda-rs.md). Execute `python .agents/skills/esda-municipal/scripts/diagnostico.py` com o interpretador do projeto na raiz. O script imprime controles, estatísticas descritivas e estimativas globais sem inferência. Use os sete grupos como variáveis contínuas.

## Convenções para implementar ou revisar

- Fixe a ordem dos códigos e confira a correspondência de cada linha com a lista de vizinhos. Queen admite contato por um ponto. Rook requer um segmento. A adjacência binária deve ser simétrica. Depois da divisão pelo grau, os pesos recíprocos podem diferir.
- Para W com linhas de soma 1 e diagonal nula, use vetores z centrados e escalados com `ddof=0`. A defasagem `W @ z` é a média padronizada dos vizinhos. Calcule `I_local = z * (W @ z)` e `I_global = mean(I_local)`. Se comparar bibliotecas, verifique o fator de escala dos locais e a ordem dos quadrantes.
- Para X focal e Y nos vizinhos, use `mean(z_x * (W @ z_y))`. Inverta as variáveis e identifique a ordem no rótulo. Compare com a associação no mesmo local e inspecione a contribuição de valores simultaneamente baixos.
- Atribua quadrantes pelos sinais do focal e da defasagem. Por exemplo, um percentual abaixo da média entre vizinhos acima da média produz BA. O mapa de inferência só o destaca como outlier se passar pelo ajuste especificado. Guarde separadamente o quadrante descritivo e a decisão estatística.
- Na inferência registre o que fica fixo, número de permutações, caudas, tratamento de empates e família de ajuste. Confira a resolução mínima de p frente ao primeiro limiar de ajuste. Um pseudo-p de uma cauda exige conversão coerente com o protocolo.

## Casos de controle

Em uma linha com quatro áreas ligadas apenas às adjacentes, `[1, 1, 3, 3]` produz I global 0,5 e `[1, 3, 1, 3]` produz −1. Uma constante é indefinida. Uma ilha precisa de decisão documentada. Em um mapa embaralhado com a mesma chave, os resultados por código devem coincidir após realinhamento.
