# Religiões no Rio Grande do Sul

Estudo independente com dados do IBGE. O mapa usa os 497 municípios de 2022. Os gráficos acompanham o município selecionado ou o total estadual nos Censos de 1991, 2000, 2010 e 2022.

## Análise espacial exploratória

A [ESDA do RS](specs/001-esda-rs.md) mostra os agrupamentos e contrastes locais de sete grupos em 2022 e a associação entre Umbanda e Candomblé e a população espírita. O [guia dos agentes](AGENTS.md#ciência-de-dados-orientada-por-especificações) distribui as etapas entre os especialistas e indica as skills do projeto.

Após gerar a base local, execute `python src/esda_rs.py` no mesmo ambiente. Abra `saidas/esda/Atlas_LISA_RS_2022.pdf` para consultar os sete mapas e os três diagramas. As tabelas na mesma pasta incluem os p ajustados por grupo e um controle adicional de sensibilidade para Umbanda e Candomblé.

## Reprodução no Windows ou WSL

Use Python 3.12 de 64 bits e execute os comandos na raiz do projeto. As versões em requirements.txt correspondem ao ambiente de validação. A instalação inicial das dependências pode precisar de internet.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe gerar.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### Linux e WSL

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python gerar.py
.venv/bin/python -m unittest discover -s tests -v
```

Por padrão, a geração é local e usa a extração de 29/12/2026 em `dados/`. O programa cria `saidas/`. O HTML é autônomo e abre por duplo clique. O ZIP também contém o HTML pronto em `exemplo/`.

| Comando no ambiente virtual | Resultado |
|---|---|
| `python gerar.py` | Recria o estudo completo usando as bases incluídas |
| `python gerar.py --sem-pdf` | Recria HTML, GeoPackage, projeção e CSVs sem renderizar o atlas nem os PNGs |
| `python gerar.py --atualizar` | Baixa novamente os dados públicos, processa os microdados e substitui as bases locais e saídas |

A atualização completa transfere cerca de 700 MiB. Execute em uma cópia para conservar a extração original. As consultas usam Requests e respeitam as variáveis de ambiente HTTP_PROXY, HTTPS_PROXY e REQUESTS_CA_BUNDLE. O modo local dispensa consultas externas. As URLs exatas estão em `fontes.json`. O ZIP não distribui registros individuais.

## Usar o painel

1. Escolha um dos três painéis. **Grupos (%)** abre por padrão com Porto Alegre. **Evolução** compara as distribuições e calcula variações até 2022. **Vertentes cristãs** mostra a composição evangélica e uma tabela das denominações.
2. Clique em um polígono, selecione uma sugestão ou pesquise pelo nome completo ou código IBGE de sete dígitos. O mapa permite arrastar, ampliar e reduzir. Ajustar mapa altera apenas o enquadramento.
3. Selecione **RS agregado** para usar os totais estaduais. O botão **Município** recupera o último município. Clicar em outro município retorna ao recorte local. O painel escolhido continua ativo. A unidade das tabelas e a preferência de ano-base ficam em memória enquanto a página estiver aberta.
4. A camada temática representa apenas 2022. O seletor de tema altera as cores, o destaque do painel inicial e os municípios sugeridos. A data dos dados históricos aparece nos gráficos, independentemente do tema.

## Arquivos gerados

| Saída | Uso |
|---|---|
| Mapa_religioes_RS.html | Mapa SVG interativo, dados e código JS incorporados |
| Atlas_religioes_RS.pdf | Oito páginas A3 vetoriais. A diagramação foi reconstruída em Python a partir do estudo, com os mesmos valores de referência e notas municipais ampliadas |
| 01 a 08 em PNG | Um arquivo por página, incluindo os gráficos de evolução e vertentes |
| serie_historica.csv | Série longa por recorte, Censo e grupo, com estimativas, percentual na população 10+ e percentual entre evangélicos quando aplicável |
| religiao_rs_2022.gpkg | Camada municipios_rs em SIRGAS 2000, EPSG 4674 |
| municipios_rs_2022.csv | Atributos da camada, sem geometria |
| legendas.csv e Albers_RS.prj | Classes, cores, números de municípios e sistema de referência da apresentação |

Nos CSVs, o separador é ponto e vírgula, o decimal é vírgula e o texto usa UTF-8 com BOM. Na série, cd_ibge 43 representa a UF. Os demais códigos representam municípios. Filtre um nível territorial antes de calcular totais. Para mapas no ArcGIS Pro ou QGIS, simbolize `classe` por valores únicos ou `pc_*` pelas faixas da legenda. As proporções estão em escala de 0 a 100.

## Dados e métodos

A população de referência tem 10 anos ou mais. As estimativas estaduais usam a UF diretamente. As séries seguem os limites vigentes em cada Censo e o código municipal correspondente. Não foi feita interpolação retroativa sobre a malha de 2022. Municípios desmembrados podem alterar a série daqueles que lhes deram origem. A ausência de uma linha na série significa indisponibilidade, enquanto o número zero representa uma estimativa nula.

| Ano | Municípios com dados | Procedimento |
|---|---:|---|
| 1991 | 333 | SIDRA 139 para a UF, excluindo 0–4 e 5–9 anos. Para municípios e detalhes da UF, amostra CD91AMOUP43.DBF, IDADEANO ≥ 10, soma de PESO por RELIGIAO. A identificação junta 43 e MUNICNUM aos seis primeiros dígitos do código atual |
| 2000 | 467 | SIDRA 2107 para os grupos. Vertentes e denominações nos microdados PES43.txt, idade ≥ 10, código V4090, peso P001 com oito casas implícitas |
| 2010 | 496 | SIDRA 2107 para os grupos e ramos. Denominações na 2103, total menos 0–4 e 5–9 |
| 2022 | 497 | SIDRA 9537, variável 140, classificação 133 e totais de sexo e idade. Resultados preliminares da amostra |

Em 1991, os códigos de religião de 21 a 30, 31 a 45 e 49 com 86 formam os três ramos municipais. As respostas 85, 89 e 99 compõem a categoria de resposta sem classificação. Em 2000, os ramos usam 210–289, 310–489 e o conjunto de 300 com 490–499. A inclusão de 400–419 desloca 18.114 pessoas para o ramo pentecostal quando comparado à tabela 2107, sem alterar o total evangélico. Os códigos completos para as denominações ficam em `src/tratamento.py`.

A série principal soma cat, eva, sem, umb, esp, rest e nod. Em 2022, rest soma outras religiosidades e tradições indígenas. Nos demais anos é o saldo não negativo depois dos seis grupos identificados. O painel inicial mantém outras religiosidades e tradições indígenas separadas. As denominações são recortes de categorias maiores. Evite somar subtotais e denominações. As barras do painel cristão usam o total evangélico. A tabela usa população 10+ ou contagens, conforme a escolha do usuário. A Universal é uma denominação selecionada. Não há estimativa de todo o segmento neopentecostal.

O [IBGE, Nota metodológica 06/2026](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102314.pdf), pp. 12–15, descreve a mudança de coleta e as limitações da comparação das subdivisões evangélicas de 2022 com 2010. Não imputamos denominações em 2022. A classificação ortodoxa segue a categoria Católica Ortodoxa. Em 2000, exclui o código separado Ortodoxa Cristã.

Os dados são amostrais. A ordenação é descritiva, sem teste de significância. Pesos e arredondamentos podem gerar pequenas diferenças entre somas de grupos e totais. Os arquivos `micro*.json.gz` contêm somas ponderadas por município e categoria e a soma independente para a UF. Os arquivos `base*.json.gz` e `det*.json.gz` contêm as respostas do IBGE. O arquivo de hidrografia é derivado das águas de contexto do Natural Earth recortadas e da costa da malha, em quilômetros projetados.

A malha v3 usa UF 43, intrarregião município, período 2022 e qualidade máxima. O tratamento corrige uma autointerseção de Rio Grande e verifica os 497 códigos. A projeção do mapa é Albers equivalente em SIRGAS 2000, com paralelos 28° e 33° S e origem 30,5° S, 53,5° O. Os pontos representam posições internas, sem representar coordenadas de sedes.

## Organização e validação

- `src/fontes.py` monta as chamadas HTTPS e baixa as bases públicas.
- `src/microdados.py` processa os registros em blocos e tabula as estimativas.
- `src/tratamento.py` compatibiliza as categorias e calcula as participações.
- `src/geografia.py` valida, projeta e exporta a camada.
- `src/atlas.py` desenha mapas, gráficos e tabelas em PDF e exporta PNGs.
- `src/html_mapa.py` junta SVG, JSON, CSS e JavaScript ao modelo HTML.
- `src/painel.js` mantém o painel e o recorte geográfico em variáveis independentes.
- `tests/referencia_atlas.csv` é a referência de conferência dos 71 valores estaduais disponíveis. O gerador não usa esse arquivo como fonte.
- `tests/test_estudo.py` verifica dados, cobertura, geometria e saídas. Execute depois de gerar o atlas completo.

Para executar também o teste de navegação, instale o Playwright no ambiente virtual e execute os comandos abaixo. O teste cobre seleção por mapa, pesquisa, ranking, unidade, recorte estadual, ausência de série e preservação do painel.

```bash
python -m pip install playwright
python -m playwright install chromium
python tests/navegador.py
```

Se já houver um Chromium disponível, a variável BROWSER_BIN aceita o caminho absoluto do executável. CAPTURAS pode apontar para uma pasta existente para guardar capturas de teste.
