from datetime import datetime
from pathlib import Path
from textwrap import dedent

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator

PROJECT_ROOT = Path.home() / "projects" / "covid_data_pipeline"
VENV_PYTHON = PROJECT_ROOT / ".venv" / "bin" / "python"

with DAG(
    dag_id="covid_data_pipeline",
    start_date=datetime(2024, 1, 1),
    schedule="@daily",
    catchup=False,
    tags=["covid", "gcp", "spark"],
) as dag:

    # 1️⃣ Upload raw CSV
    upload_raw = BashOperator(
        task_id="upload_raw_csv_to_gcs",
        bash_command=(
            f"cd {PROJECT_ROOT} && "
            f"gsutil -m cp data/us-counties-*.csv "
            f"gs://covid-data-pipeline-490402-data-lake-bucket/raw/"
        ),
    )

    # 2️⃣ Transform with Spark
    transform_data = BashOperator(
        task_id="transform_covid_data",
        bash_command=(
            f"cd {PROJECT_ROOT} && "
            f"{VENV_PYTHON} spark_jobs/transform_covid.py"
        ),
    )

    # 3️⃣ Upload Parquet to GCS
    upload_parquet = BashOperator(
        task_id="upload_parquet_to_gcs",
        bash_command=(
            f"cd {PROJECT_ROOT} && "
            "gsutil -m rsync -r "
            "data/processed/all_years "
            "gs://covid-data-pipeline-490402-data-lake-bucket/processed"
        ),
    )

    # 4️⃣ Load data into BigQuery per year
    load_bigquery_2020 = BashOperator(
        task_id="load_bigquery_2020",
        bash_command=(
            "bq load --source_format=PARQUET covid_data.covid_cases "
            "gs://covid-data-pipeline-490402-data-lake-bucket/processed/year=2020/*.parquet"
        ),
    )

    load_bigquery_2021 = BashOperator(
        task_id="load_bigquery_2021",
        bash_command=(
            "bq load --source_format=PARQUET covid_data.covid_cases "
            "gs://covid-data-pipeline-490402-data-lake-bucket/processed/year=2021/*.parquet"
        ),
    )

    load_bigquery_2022 = BashOperator(
        task_id="load_bigquery_2022",
        bash_command=(
            "bq load --source_format=PARQUET covid_data.covid_cases "
            "gs://covid-data-pipeline-490402-data-lake-bucket/processed/year=2022/*.parquet"
        ),
    )

    # 5️⃣ Create analytics tables for dashboard
    create_tables = BashOperator(
        task_id="create_dashboard_tables",
        bash_command=dedent(
            """
            bq query --use_legacy_sql=false <<'SQL'
            CREATE OR REPLACE TABLE covid_data.state_cases AS
            SELECT
                state,
                EXTRACT(YEAR FROM date) AS year,
                SUM(cases) AS total_cases,
                SUM(deaths) AS total_deaths
            FROM covid_data.covid_cases
            GROUP BY state, EXTRACT(YEAR FROM date);

            CREATE OR REPLACE TABLE covid_data.time_series_cases AS
            SELECT
                date,
                EXTRACT(YEAR FROM date) AS year,
                SUM(cases) AS total_cases,
                SUM(deaths) AS total_deaths
            FROM covid_data.covid_cases
            GROUP BY date, EXTRACT(YEAR FROM date)
            ORDER BY date;
            SQL
            """
        )
    )

    # Task dependencies
    upload_raw >> transform_data >> upload_parquet
    upload_parquet >> load_bigquery_2020 >> load_bigquery_2021 >> load_bigquery_2022 >> create_tables