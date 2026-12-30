---
name: dados-censitarios
description: Audite tabelas dos Censos de religião, participações municipais e junções com a malha do IBGE antes de analisar séries ou treinar modelos.
---

# Contrato dos dados censitários

Leia as regras de comparabilidade em `AGENTS.md`. Use `gerar.py --sem-pdf` na raiz se precisar materializar as tabelas e o GeoPackage a partir do snapshot local.

| Entrada em `saidas/` | Chave | Uso |
| --- | --- | --- |
| `religiao_rs_2022.gpkg` na camada `municipios_rs` | `cd_mun` | Geometrias e atributos de 2022 na mesma linha |
| `municipios_rs_2022.csv` | `cd_mun` | Conferência tabular dos mesmos atributos |
| `serie_historica.csv` | `cd_ibge, ano, id` | Recortes históricos e totais estaduais |

Leia CSV com `sep=";"`, `decimal=","`, `encoding="utf-8-sig"` e códigos como texto. Antes de pivotar, separe a UF 43, teste unicidade da chave composta e confirme a cobertura por ano. Use `pivot` para revelar duplicatas. Em junções, compare os conjuntos de chaves dos dois lados e exija a cardinalidade prevista com `validate`. Relate perdas por ano e código.

Para conferir 2022, recalcule `100 * grupo / pop10` e compare com `pc_grupo`. Na série use `pc_pop10` e lembre que `rest` equivale a `ind + out` em 2022. Confira o dicionário em `src/estilo.json`. Uma categoria ausente é indisponível. Preserve zeros observados e mantenha denominações fora da soma de grupos.

Entregue uma tabela por variável com unidade, denominador, n válido, ausências, zeros, quartis e extremos identificados por código. Diferencie a média municipal simples da participação estadual. Compare limites históricos somente com uma regra territorial explícita.
