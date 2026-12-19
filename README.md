# Logistics Analytics Brasil

**Análise de desempenho logístico no e-commerce brasileiro**

Autor: **Luiz Santos** | Status: versão inicial — dados e resultados reais pendentes

## Sobre o projeto

Projeto de portfólio que conecta minha formação em Tecnologia em Logística e minha experiência em centros de distribuição, expedição, estoques, WMS e SAP ERP aos estudos em Análise de Dados na EBAC. O foco é apoiar decisões de operações e transportes com indicadores reproduzíveis.

## Perguntas de negócio

- Qual é o percentual de entregas realizadas dentro do prazo prometido?
- Quais estados têm maior taxa de atrasos e volume relevante de pedidos?
- Qual o prazo médio entre compra e entrega e entre compra e transferência à transportadora?
- Qual o valor médio do frete por pedido? Como varia entre estados?
- Como evoluem o volume de pedidos e os cancelamentos?

## Dados

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce): aproximadamente 100 mil pedidos históricos (2016–2018). Baixe os CSVs diretamente da fonte e observe seus termos de uso. Não são dados internos do Mercado Livre, da Luft Solutions ou de outros empregadores. Consulte [data/README.md](data/README.md).

## Metodologia e indicadores

A unidade da análise é o pedido (`order_id`). Os valores de frete dos itens são agregados por pedido **antes** das junções. O estado é o do cliente, não o do vendedor. Datas inválidas tornam-se ausentes; registros com chaves duplicadas interrompem o processamento para revisão.

| Indicador | Regra |
|---|---|
| Volume | Contagem de pedidos únicos, todos os status |
| OTD | Entregas válidas na data prometida ou antes / entregas válidas |
| Atraso | Entregas válidas após a data prometida / entregas válidas |
| Lead time | Dias entre compra e entrega; apenas entregas válidas |
| Tempo até transportadora | Dias entre compra e transferência à transportadora; datas válidas e duração não negativa |
| Frete médio | Média do valor de frete agregado nos pedidos com frete informado |
| Cancelamentos | Pedidos com status `canceled` / todos os pedidos |

Para OTD, compara-se o dia civil, sem exigir horário específico na data prometida. Entregas válidas têm status `delivered`, datas de compra, entrega e previsão preenchidas, entrega não anterior à compra e previsão não anterior à compra. Taxas com denominador zero ficam ausentes. A comparação regional deve considerar o volume e evitar conclusões causais.

## Ferramentas

Python, Pandas, Matplotlib, Jupyter, SQLite/SQL, Excel e Git/GitHub.

## Como executar

1. Clone o repositório e abra o terminal na raiz.
2. Crie um ambiente virtual (opcional, recomendado): `python -m venv .venv`. Ative-o com `source .venv/bin/activate` no Linux/macOS ou `.venv\Scripts\activate` no Windows.
3. Instale as dependências: `python -m pip install -r requirements.txt`.
4. Baixe e extraia os quatro CSVs descritos em `data/README.md` para `data/raw/`.
5. Execute `python -m src.pipeline` na raiz. O script cria a base tratada, banco SQLite, indicadores, gráficos e uma planilha Excel.
6. Para explorar o projeto, abra `jupyter notebook` na raiz e execute os notebooks em ordem. As consultas SQL podem ser executadas no banco `data/processed/logistics.db`.

## Estrutura

```text
logistics-analytics-brasil/
├── README.md
├── .gitignore
├── requirements.txt
├── data/
│   ├── README.md
│   ├── raw/
│   └── processed/
├── notebooks/
│   ├── 01_exploracao.ipynb
│   ├── 02_tratamento.ipynb
│   └── 03_analise_kpis.ipynb
├── src/
│   ├── __init__.py
│   └── pipeline.py
├── sql/indicadores.sql
├── dashboards/README.md
├── images/README.md
└── reports/relatorio_analitico.md
```

## Entregáveis e próximos passos

- [x] Estrutura inicial, metodologia, notebooks e código.
- [ ] Baixar e validar a base pública real.
- [ ] Executar as análises e conferir os resultados em SQL.
- [ ] Revisar a planilha, publicar gráficos agregados e escrever conclusões.
- [ ] Fixar o projeto no perfil do GitHub e divulgar no LinkedIn.

## Limitações

A base é histórica e observacional; não informa capacidade de veículos, rotas efetivas, custos internos, estoque ou SLA contratual detalhado. O valor de frete informado não equivale necessariamente ao custo operacional de transporte. Não é possível atribuir causalidade ou calcular OTIF sem informações adicionais. Nenhum resultado numérico real é apresentado nesta versão inicial.

## Sobre o autor

Luiz Santos — Tecnólogo em Logística, Técnico em Logística e estudante de Análise de Dados pela EBAC. Experiência em operações logísticas, expedição, inventários e e-commerce.

[GitHub](https://github.com/luiz-analytics) | [LinkedIn](https://www.linkedin.com/in/-luiz-santos-/)
