# Pipeline ETL Superstore — Arquitetura Medalhão, Airflow e Data Warehouse PostgreSQL

Projeto prático de **Engenharia de Dados** que constrói um pipeline ETL completo de ponta a ponta utilizando o dataset público **Superstore Sales (Kaggle)**, estruturado na **Arquitetura Medalhão (Bronze → Prata → Ouro)**, orquestrado com **Apache Airflow** em **Docker** e modelado em **Star Schema** no **PostgreSQL**.

## Arquitetura do Projeto

```text
data/raw/Sales.csv
        │
        ▼  [1. Extract - src/extract.py]
Camada BRONZE  ──▶  data/bronze/sales_bronze.parquet
        │
        ▼  [2. Transform - src/transform.py]
Camada PRATA   ──▶  data/silver/sales_silver.parquet
        │
        ▼  [3. Load - src/load.py]
Camada OURO    ──▶  PostgreSQL DW (Star Schema: dim_* e fato_vendas)
```

*Todo o fluxo é orquestrado pela DAG `superstore_medalhao_etl` no Apache Airflow (`bronze >> silver >> gold`).*

## Modelagem Dimensional (Star Schema — Schema `dw`)

- **`dw.dim_cliente`**: dados de clientes e segmento (`sk_cliente`, `customer_id`, `customer_name`, `segment`)
- **`dw.dim_produto`**: catálogo de produtos e categorias (`sk_produto`, `product_id`, `product_name`, `category`, `sub_category`)
- **`dw.dim_localidade`**: localização geográfica (`sk_localidade`, `country`, `region`, `state`, `city`, `postal_code`)
- **`dw.dim_tempo`**: calendário de pedidos (`sk_tempo`, `data_completa`, `ano`, `trimestre`, `mes`, `nome_mes`, `dia`)
- **`dw.fato_vendas`**: granularidade de 1 linha por item de venda, com chaves substitutas (`sk_*`), métrica derivada `dias_envio` e valor de venda (`sales`).

## Tecnologias Utilizadas

- **Python** (`pandas`, `pyarrow`, `psycopg2`)
- **Apache Parquet** (camadas Bronze e Prata)
- **PostgreSQL 16** (Data Warehouse — Camada Ouro)
- **Apache Airflow 2.10** (Orquestração)
- **Docker & Docker Compose** (Infraestrutura reproduzível)

## Como Executar Localmente

1. Copie o arquivo de variáveis de ambiente:
   ```powershell
   Copy-Item .env.example .env
   ```

2. Suba o PostgreSQL e o Airflow:
   ```powershell
   docker compose up -d --build
   ```

3. Crie as tabelas do Star Schema no PostgreSQL:
   ```powershell
   Get-Content sql\create-dw.sql | docker exec -i superstore_postgres psql -U dw_user -d superstore_dw
   ```

4. Recupere a senha do usuário `admin` do Airflow e acesse **http://localhost:8080**:
   ```powershell
   docker exec superstore_airflow cat /opt/airflow/standalone_admin_password.txt
   ```

5. Ative e execute a DAG **`superstore_medalhao_etl`** pela interface do Airflow.

6. Execute as consultas analíticas no Data Warehouse:
   ```powershell
   Get-Content sql\analytics_queries.sql | docker exec -i superstore_postgres psql -U dw_user -d superstore_dw
   ```
