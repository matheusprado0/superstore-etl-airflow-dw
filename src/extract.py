from pathlib import Path

import pandas as pd

# Caminhos a partir da raiz do projeto (/opt/airflow dentro do Docker)
BASE_DIR = Path(__file__).resolve().parents[1]
RAW_PATH = BASE_DIR / "data" / "raw" / "Sales.csv"
BRONZE_PATH = BASE_DIR / "data" / "bronze" / "sales_bronze.parquet"


def extrair_para_bronze() -> None:
    print(f"Lendo CSV bruto de: {RAW_PATH}")

    # dtype={"Postal Code": str} evita o pandas transformar CEP em número decimal (ex: 42420.0)
    df = pd.read_csv(RAW_PATH, dtype={"Postal Code": str})

    # Garante que a pasta data/bronze exista e salva no formato Parquet
    BRONZE_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(BRONZE_PATH, index=False)

    csv_kb = RAW_PATH.stat().st_size / 1024
    parquet_kb = BRONZE_PATH.stat().st_size / 1024

    print(f"Bronze salva em: {BRONZE_PATH}")
    print(f"Linhas: {len(df)} | Colunas: {len(df.columns)}")
    print(f"Tamanho: CSV = {csv_kb:.1f} KB  ->  Parquet = {parquet_kb:.1f} KB")


if __name__ == "__main__":
    extrair_para_bronze()