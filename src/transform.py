from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
BRONZE_PATH = BASE_DIR / "data" / "bronze" / "sales_bronze.parquet"
SILVER_PATH = BASE_DIR / "data" / "silver" / "sales_silver.parquet"


def transformar_para_prata() -> None:
    print(f"Lendo Bronze de: {BRONZE_PATH}")
    df = pd.read_parquet(BRONZE_PATH)

    # 1. Padroniza nomes das colunas para snake_case (ex: "Order Date" -> "order_date")
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
        .str.replace("-", "_", regex=False)
    )

    # 2. Remove linhas duplicadas pelo row_id
    df = df.drop_duplicates(subset=["row_id"])

    # 3. Remove espaços sobrando no início/fim de todas as colunas de texto
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip()

    # 4. Trata nulos reais do dataset (ex: alguns CEPs vazios em Burlington/Vermont)
    nulos_cep_antes = df["postal_code"].isna().sum()
    df["postal_code"] = df["postal_code"].fillna("00000")

    # 5. Converte textos DD/MM/YYYY em datas reais
    df["order_date"] = pd.to_datetime(df["order_date"], format="%d/%m/%Y")
    df["ship_date"] = pd.to_datetime(df["ship_date"], format="%d/%m/%Y")

    # 6. Cria coluna de negócio derivada: quantos dias levou entre pedido e envio
    df["dias_envio"] = (df["ship_date"] - df["order_date"]).dt.days

    # 7. Garante tipos numéricos corretos e remove eventuais vendas <= 0
    df["row_id"] = df["row_id"].astype(int)
    df["sales"] = df["sales"].round(2)
    df = df[df["sales"] > 0]

    # 8. Salva o resultado limpo na Camada Prata
    SILVER_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SILVER_PATH, index=False)

    print(f"Prata salva em: {SILVER_PATH}")
    print(f"CEPs nulos corrigidos: {nulos_cep_antes}")
    print(f"Média de dias para envio: {df['dias_envio'].mean():.1f} dias")
    print(f"Total de linhas limpas na Prata: {len(df)}")


if __name__ == "__main__":
    transformar_para_prata()