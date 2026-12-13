CREATE SCHEMA IF NOT EXISTS dw;

-- Dimensão Cliente (Quem comprou)
CREATE TABLE IF NOT EXISTS dw.dim_cliente (
    sk_cliente    SERIAL PRIMARY KEY,
    customer_id   VARCHAR(30) UNIQUE NOT NULL,
    customer_name VARCHAR(150) NOT NULL,
    segment       VARCHAR(50) NOT NULL
);

-- Dimensão Produto (O que foi vendido)
CREATE TABLE IF NOT EXISTS dw.dim_produto (
    sk_produto   SERIAL PRIMARY KEY,
    product_id   VARCHAR(50) UNIQUE NOT NULL,
    product_name VARCHAR(255) NOT NULL,
    category     VARCHAR(80) NOT NULL,
    sub_category VARCHAR(80) NOT NULL
);

-- Dimensão Localidade (Onde aconteceu a venda)
CREATE TABLE IF NOT EXISTS dw.dim_localidade (
    sk_localidade SERIAL PRIMARY KEY,
    country       VARCHAR(80) NOT NULL,
    region        VARCHAR(50) NOT NULL,
    state         VARCHAR(80) NOT NULL,
    city          VARCHAR(100) NOT NULL,
    postal_code   VARCHAR(20) NOT NULL,
    UNIQUE (country, region, state, city, postal_code)
);

-- Dimensão Tempo (Quando o pedido foi feito)
CREATE TABLE IF NOT EXISTS dw.dim_tempo (
    sk_tempo      INTEGER PRIMARY KEY,
    data_completa DATE UNIQUE NOT NULL,
    ano           INTEGER NOT NULL,
    trimestre     INTEGER NOT NULL,
    mes           INTEGER NOT NULL,
    nome_mes      VARCHAR(20) NOT NULL,
    dia           INTEGER NOT NULL
);

-- Tabela Fato (Granularidade: 1 linha = 1 item de venda do CSV)
CREATE TABLE IF NOT EXISTS dw.fato_vendas (
    sk_venda        SERIAL PRIMARY KEY,
    row_id          INTEGER UNIQUE NOT NULL,
    order_id        VARCHAR(30) NOT NULL,
    sk_cliente      INTEGER NOT NULL REFERENCES dw.dim_cliente(sk_cliente),
    sk_produto      INTEGER NOT NULL REFERENCES dw.dim_produto(sk_produto),
    sk_localidade   INTEGER NOT NULL REFERENCES dw.dim_localidade(sk_localidade),
    sk_tempo_pedido INTEGER NOT NULL REFERENCES dw.dim_tempo(sk_tempo),
    ship_date       DATE NOT NULL,
    ship_mode       VARCHAR(50) NOT NULL,
    dias_envio      INTEGER NOT NULL,
    sales           NUMERIC(12, 2) NOT NULL
);