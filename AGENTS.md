# Religiões no Rio Grande do Sul

Estudo independente de distribuição religiosa nos Censos de 1991, 2000, 2010 e 2022. Use o README para operação do painel e detalhes das fontes. Preserve a extração de 29/12/2026, as definições estatísticas e a identidade visual ao trabalhar na reprodução.

## Ciência de dados orientada por especificações

Para estudos de distribuição espacial, o agente principal coordena as tarefas a partir de uma especificação em `specs/`. Comece pela [ESDA 001 do RS](specs/001-esda-rs.md). Ao abrir outro estudo, defina pergunta, unidade, fontes, hipóteses, desenho, entregas e critérios de aceite antes de interpretar resultados. Registre mudanças de método, motivação e impacto na especificação.

| Subagente em `.codex/agents/` | Quando delegar | Skill do projeto |
| --- | --- | --- |
| `dados_censitarios` | Auditar base e preparar junções | `$dados-censitarios` |
| `analista_esda` | Construir vizinhanças, calcular Moran e mapear LISA | `$esda-municipal` |
| `geografia_cultural` | Confrontar padrões com fontes regionais e casos discordantes | `$geografia-cultural` |
| `economia_espacial` | Avaliar mecanismos, controles e modelos espaciais | `$economia-espacial` |
| `ml_espacial` | Desenvolver tipologias ou avaliar predição fora da amostra | `$ml-tabular-espacial` |
| `revisor_ds` | Reproduzir cálculos e verificar os critérios de aceite | Skills pertinentes à etapa |

Em uma execução completa do estudo, delegue a cada especialista sua etapa. Informe o ID da hipótese, insumos, escopo de escrita e evidência esperada. Aguarde a validação da base antes dos testes. Após os cálculos, geografia e economia podem trabalhar em paralelo sobre as mesmas tabelas em leitura. Acione ML quando houver uma pergunta de modelagem. Para tarefas pontuais, use diretamente a skill pertinente em `.agents/skills/`.

Cada especialista devolve achados, arquivos ou comandos, limitações e pendências. O agente principal resolve divergências com verificações reproduzíveis, solicita revisão independente ao `revisor_ds` e registra o estado de cada entrega. Guarde saídas analíticas em `saidas/esda/`. Preserve as regras de reprodução abaixo.

## Reprodução e testes

Use Python 3.12 de 64 bits, as versões fixadas em `requirements.txt` e execute os comandos na raiz. No PowerShell:

```powershell
uv venv --python 3.12 .venv
uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
.\.venv\Scripts\python.exe gerar.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

No Linux ou WSL, use `.venv/bin/python` como interpretador. A geração padrão lê as bases locais em `dados/` e grava em `saidas/`. Use `--sem-pdf` para gerar HTML e arquivos SIG e tabulares. A suíte completa requer o atlas PDF e os oito PNGs. Para testar o navegador, instale `playwright` com `uv pip install --python <interpretador> playwright`, execute `python -m playwright install chromium` e depois `python tests/navegador.py` com o mesmo interpretador. `BROWSER_BIN` aceita o caminho absoluto de um Chromium existente.

Reserve `--atualizar` para uma nova extração autorizada, de preferência em uma cópia. A opção transfere cerca de 700 MiB e substitui as bases locais e saídas. Preserve o snapshot original para conferir diferenças.

## Arquitetura

| Componente | Responsabilidade |
| --- | --- |
| `gerar.py` | Orquestra tratamento, exportação tabular e SIG, projeção, HTML e atlas. Extração e tabulação dos microdados são acionadas por `--atualizar`. |
| `src/fontes.py`, `fontes.json` | Consultas de agregados e malhas do IBGE, URLs de origem e downloads. `dados/base*.json.gz` e `dados/det*.json.gz` guardam as respostas. |
| `src/microdados.py` | Lê amostras em blocos, filtra idade e acumula pesos por religião e recorte. `dados/micro*.json.gz` guarda os agregados. Os arquivos brutos ficam em `cache/`. |
| `src/tratamento.py`, `src/estilo.json` | Harmonizam categorias, montam a série, calculam classes e concentram cortes, nomes, paletas e legendas. O objeto compartilhado traz dados municipais de 2022 em `D`, total estadual em `U`, série em `H` e classes temáticas em `B`. |
| `src/geografia.py` | Valida e projeta a malha, carrega a hidrografia e exporta GeoPackage, atributos, legendas e PRJ. |
| `src/html_mapa.py`, `src/mapa.html`, `src/mapa.css`, `src/painel.js` | Geram o HTML autônomo com SVG, dados, estilos e JavaScript incorporados. `exemplo/` contém uma cópia pronta para conferência. |
| `src/atlas.py` | Renderiza oito páginas vetoriais A3 com ReportLab e exporta um PNG por página com PDFium. Usa a malha projetada e o mesmo objeto de dados do painel. |

## Comparabilidade estatística

- Use a população de **10 anos ou mais**. A UF usa a consulta estadual ou a tabulação estadual direta dos pesos, conforme a fonte. O código `43` identifica a UF e os códigos de sete dígitos identificam municípios. Separe os níveis territoriais em qualquer agregação dos CSVs.
- A série respeita os limites vigentes no Censo. As coberturas são 333, 467, 496 e 497 municípios, respectivamente. Desmembramentos podem afetar comparações. Preserve a diferença entre ano indisponível e estimativa zero.
- **1991:** use SIDRA 139 para grupos e ramos estaduais com exclusão de 0–4 e 5–9 anos. Use `CD91AMOUP43.DBF` para municípios e denominações estaduais, com `IDADEANO`, `RELIGIAO` e `PESO`. Cruze `43` + `MUNICNUM` com os seis primeiros dígitos do código atual. Os ramos municipais usam 21–30, 31–45 e 49 com 86. Os códigos 85, 89 e 99 compõem a resposta sem classificação.
- **2000:** use SIDRA 2107 para grupos e `PES43.txt` para ramos e denominações, com `V4090` e peso `P001` de oito casas implícitas. Os ramos usam 210–289, 310–489 e 300 com 490–499. A inclusão de 400–419 desloca 18.114 pessoas para o ramo pentecostal em relação à 2107, com o mesmo total evangélico.
- **2010:** use SIDRA 2107 para grupos e ramos e SIDRA 2103 para denominações, subtraindo 0–4 e 5–9 anos. **2022:** use SIDRA 9537, variável 140, classificação 133 e totais de sexo e idade. São resultados preliminares da amostra. Mantenha ramos e denominações de 2022 indisponíveis devido à mudança na coleta descrita na Nota metodológica 06/2026 do IBGE.
- A série geral usa `cat`, `eva`, `sem`, `umb`, `esp`, `rest` e `nod`. `rest` é o saldo não negativo nos censos anteriores a 2022. Em 2022 equivale a `ind + out`, exibidos separadamente em Grupos (%). As barras de vertentes usam o total evangélico. As tabelas usam contagens ou percentual da população 10+. Denominações se sobrepõem aos agregados que as incluem. A Universal representa apenas a denominação selecionada. Em 2000, Católica Ortodoxa exclui o código separado Ortodoxa Cristã.
- Preserve a soma ponderada antes do arredondamento de cada categoria. As verificações admitem diferença de até três pessoas para a soma dos grupos e quatro para os ramos. Rankings são descritivos. A variação de participação é expressa em pontos percentuais.

## Cartografia e convenções

- Preserve os 497 códigos da malha IBGE de 2022 e a correção de validade que abrange Rio Grande. Exporte a camada `municipios_rs` em SIRGAS 2000 geográfico (EPSG:4674). Para o atlas e o mapa, use Albers equivalente em SIRGAS 2000, com paralelos 28° e 33° S e origem 30,5° S e 53,5° O. As coordenadas são convertidas de metros para quilômetros para desenho. A hidrografia combina águas do Natural Earth com a costa da malha. Pontos internos são referências gráficas.
- Preserve os cortes de `CORTES`, as classes de predominância, a distinção de zero onde prevista na legenda e a correspondência de cores entre `estilo.json`, atlas, painel e exportações. Em mudanças autorizadas de classes, confira os limites e os totais de municípios por faixa.
- Mantenha independentes o painel ativo, o recorte estadual ou municipal, o tema de 2022 e o enquadramento. Preserve a seleção inicial de Porto Alegre e os três painéis **Grupos (%)**, **Evolução** e **Vertentes cristãs**. Teste busca por nome e código, seleção no mapa e no ranking, troca de unidade, ano-base e telas estreitas.
- Edite os fontes em `src/` e regenere as entregas. Use português nos textos e rótulos. CSVs usam ponto e vírgula, vírgula decimal e UTF-8 com BOM. Percentuais são armazenados em escala de 0 a 100. Mantenha `.venv/`, `cache/` e `saidas/` fora do versionamento.
- Use `tests/referencia_atlas.csv` como controle independente dos 71 valores estaduais disponíveis. Se uma mudança metodológica for autorizada, registre fonte, regra, denominadores, recortes afetados e impacto quantitativo antes de atualizar resultados ou referências. Execute os testes sobre saídas recém-geradas e registre qualquer etapa que ficou sem validação.
