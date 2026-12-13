import os
from pathlib import Path

import pandas as pd
import psycopg2
from psycopg2.extras import execute_values

BASE_DIR = Path(__file__).resolve().parents[1]
SILVER_PATH = BASE_DIR / "data" / "silver" / "sales_silver.parquet"

MESES_PT = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro",
}


def conectar_dw():
    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "postgres"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        dbname=os.getenv("POSTGRES_DB", "superstore_dw"),
        user=os.getenv("POSTGRES_USER", "dw_user"),
        password=os.getenv("POSTGRES_PASSWORD", "dw_password"),
    )


def carregar_para_ouro() -> None:
    print(f"Lendo Prata de: {SILVER_PATH}")
    df = pd.read_parquet(SILVER_PATH)

    conn = conectar_dw()
    try:
        with conn:
            with conn.cursor() as cur:
                # 1. Dimensão Cliente
                clientes = list(
                    df[["customer_id", "customer_name", "segment"]]
                    .drop_duplicates(subset=["customer_id"])
                    .itertuples(index=False, name=None)
                )
                execute_values(
                    cur,
                    """
                    INSERT INTO dw.dim_cliente (customer_id, customer_name, segment)
                    VALUES %s
                    ON CONFLICT (customer_id) DO NOTHING;
                    """,
                    clientes,
                )

                # 2. Dimensão Produto
                produtos = list(
                    df[["product_id", "product_name", "category", "sub_category"]]
                    .drop_duplicates(subset=["product_id"])
                    .itertuples(index=False, name=None)
                )
                execute_values(
                    cur,
                    """
                    INSERT INTO dw.dim_produto (product_id, product_name, category, sub_category)
                    VALUES %s
                    ON CONFLICT (product_id) DO NOTHING;
                    """,
                    produtos,
                )

                # 3. Dimensão Localidade
                localidades = list(
                    df[["country", "region", "state", "city", "postal_code"]]
                    .drop_duplicates()
                    .itertuples(index=False, name=None)
                )
                execute_values(
                    cur,
                    """
                    INSERT INTO dw.dim_localidade (country, region, state, city, postal_code)
                    VALUES %s
                    ON CONFLICT (country, region, state, city, postal_code) DO NOTHING;
                    """,
                    localidades,
                )

                # 4. Dimensão Tempo (a partir das datas de pedido únicas)
                datas_unicas = df["order_date"].drop_duplicates()
                tempos = [
                    (
                        int(d.strftime("%Y%m%d")),
                        d.date(),
                        int(d.year),
                        int(d.quarter),
                        int(d.month),
                        MESES_PT[int(d.month)],
                        int(d.day),
                    )
                    for d in datas_unicas
                ]
                execute_values(
                    cur,
                    """
                    INSERT INTO dw.dim_tempo (sk_tempo, data_completa, ano, trimestre, mes, nome_mes, dia)
                    VALUES %s
                    ON CONFLICT (sk_tempo) DO NOTHING;
                    """,
                    tempos,
                )

                # 5. Busca as Surrogate Keys (sk_*) criadas pelo Postgres (Lookup)
                cur.execute("SELECT customer_id, sk_cliente FROM dw.dim_cliente;")
                mapa_cliente = dict(cur.fetchall())

                cur.execute("SELECT product_id, sk_produto FROM dw.dim_produto;")
                mapa_produto = dict(cur.fetchall())

                cur.execute("SELECT country, region, state, city, postal_code, sk_localidade FROM dw.dim_localidade;")
                mapa_localidade = {
                    (c, r, s, ci, p): sk for c, r, s, ci, p, sk in cur.fetchall()
                }

                # 6. Tabela Fato (liga cada venda às 4 Surrogate Keys)
                vendas = [
                    (
                        int(row.row_id),
                        row.order_id,
                        mapa_cliente[row.customer_id],
                        mapa_produto[row.product_id],
                        mapa_localidade[(row.country, row.region, row.state, row.city, row.postal_code)],
                        int(row.order_date.strftime("%Y%m%d")),
                        row.ship_date.date(),
                        row.ship_mode,
                        int(row.dias_envio),
                        float(row.sales),
                    )
                    for row in df.itertuples(index=False)
                ]
                execute_values(
                    cur,
                    """
                    INSERT INTO dw.fato_vendas (
                        row_id, order_id, sk_cliente, sk_produto, sk_localidade,
                        sk_tempo_pedido, ship_date, ship_mode, dias_envio, sales
                    )
                    VALUES %s
                    ON CONFLICT (row_id) DO NOTHING;
                    """,
                    vendas,
                )

                # 7. Resumo da carga no Data Warehouse
                for tabela in ["dim_cliente", "dim_produto", "dim_localidade", "dim_tempo", "fato_vendas"]:
                    cur.execute(f"SELECT COUNT(*) FROM dw.{tabela};")
                    total = cur.fetchone()[0]
                    print(f"dw.{tabela}: {total} linhas")
    finally:
        conn.close()


if __name__ == "__main__":
    carregar_para_ouro()