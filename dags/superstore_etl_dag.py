from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from src.extract import extrair_para_bronze
from src.load import carregar_para_ouro
from src.transform import transformar_para_prata

default_args = {
    "owner": "matheus",
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
}

with DAG(
    dag_id="superstore_medalhao_etl",
    description="Pipeline ETL Medalhao: CSV -> Bronze -> Prata -> Ouro (PostgreSQL DW)",
    default_args=default_args,
    start_date=datetime(2025, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["etl", "medalhao", "dw", "superstore"],
) as dag:

    task_bronze = PythonOperator(
        task_id="bronze_extract_csv_para_parquet",
        python_callable=extrair_para_bronze,
    )

    task_silver = PythonOperator(
        task_id="silver_transform_limpeza",
        python_callable=transformar_para_prata,
    )

    task_gold = PythonOperator(
        task_id="gold_load_star_schema_postgres",
        python_callable=carregar_para_ouro,
    )

    # Define a ordem de execução (dependências)
    task_bronze >> task_silver >> task_gold