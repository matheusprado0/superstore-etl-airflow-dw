FROM apache/airflow:2.10.4

RUN pip install --no-cache-dir pandas pyarrow psycopg2-binary