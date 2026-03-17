# COVID Data Pipeline

End-to-end data pipeline for U.S. county-level COVID data using local Spark for transformation, Google Cloud Storage for object storage, BigQuery for analytics, and Airflow for orchestration.

## What This Project Does

1. Uploads raw CSV files from `data/` to a GCS bucket.
2. Transforms and samples the data with PySpark.
3. Writes partitioned Parquet files to `data/processed/all_years`.
4. Uploads Parquet output to GCS under `processed/`.
5. Loads yearly Parquet partitions into BigQuery table `covid_data.covid_cases`.
6. Builds dashboard-ready aggregate tables:
   - `covid_data.state_cases`
   - `covid_data.time_series_cases`

## Architecture Diagram

See the architecture here:

![COVID Data Pipeline Architecture](docs/architecture.png)

## Dashboard Screenshots

### 2020 covid cases

![Dashboard 2020 covid cases](dashboard/screen-shots/2020-covid-cases.png)

### 2021 covid cases

![Dashboard 2021 covid cases](dashboard/screen-shots/2021-covid-cases.png)

### 2022 covid cases

![Dashboard 2022 covid cases](dashboard/screen-shots/2022-covid-cases.png)

## Project Structure

```text
airflow/dags/covid_pipeline_dag.py   # Orchestrates the complete pipeline
scripts/upload_data.py               # Uploads local raw CSV files to GCS
spark_jobs/transform_covid.py        # Spark transform + sampling + parquet write
terraform/main.tf                    # GCS bucket + BigQuery dataset infrastructure
data/us-counties-2020.csv            # Example raw input data
data/processed/all_years/            # Local Spark output (generated)
```

## Tech Stack

- Python 3.12
- Apache Airflow 3.1
- PySpark 4.x
- Google Cloud Storage
- BigQuery
- Terraform

## Prerequisites

- Google Cloud CLI (`gcloud`) authenticated
- BigQuery CLI (`bq`)
- Terraform installed
- Java 17 available for Spark
- Project billing enabled in GCP

## GCP Resources

Terraform creates:

- GCS bucket: `${project_id}-data-lake-bucket`
- BigQuery dataset: `covid_data`

Current default project in Terraform:

- `covid-data-pipeline-490402`

You can override at runtime:

```bash
export TF_VAR_project_id="your-project-id"
```

## Local Setup

From project root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

If needed, install dependencies from `pyproject.toml` directly:

```bash
pip install apache-airflow google-cloud-storage google-cloud-bigquery pyspark pandas pyarrow
```

## Infrastructure Setup

```bash
cd terraform
terraform init
terraform apply -auto-approve
```

## Run Pipeline Components Manually

From project root:

1. Upload raw files to GCS

```bash
source .venv/bin/activate
PROJECT_ID="covid-data-pipeline-490402" python scripts/upload_data.py
```

2. Run Spark transformation

```bash
source .venv/bin/activate
python spark_jobs/transform_covid.py
```

3. Check local Parquet output size

```bash
du -sh data/processed/all_years
du -sh data/processed/all_years/**/*.parquet
```

## Airflow Orchestration

Initialize metadata DB (Airflow 3):

```bash
source .venv/bin/activate
airflow db migrate
```

Start Airflow (single process mode):

```bash
source .venv/bin/activate
airflow standalone
```

Airflow UI:

- URL: `http://localhost:8080`
- DAG ID: `covid_data_pipeline`

The DAG tasks are:

1. `upload_raw_csv_to_gcs`
2. `transform_covid_data`
3. `upload_parquet_to_gcs`
4. `load_bigquery_2020`
5. `load_bigquery_2021`
6. `load_bigquery_2022`
7. `create_dashboard_tables`

## Verify BigQuery Outputs

```bash
bq query --use_legacy_sql=false 'SELECT * FROM covid_data.covid_cases LIMIT 10'
bq query --use_legacy_sql=false 'SELECT * FROM covid_data.state_cases LIMIT 10'
bq query --use_legacy_sql=false 'SELECT * FROM covid_data.time_series_cases LIMIT 10'
```

## Common Troubleshooting

- `project ID already in use`: choose a unique project ID and update `TF_VAR_project_id`.
- `billing not enabled`: link your project to an active billing account (free trial credits are fine).
- `airflow db init` fails: use `airflow db migrate` for Airflow 3.
- DAG not visible in UI: ensure Airflow `dags_folder` points to your DAG file and run `airflow dags reserialize`.
- `InvalidUrlError ... *gs`: usually a malformed `gsutil` path from missing whitespace.
- `Unexpected keyword SQL`: heredoc terminator indentation in BashOperator SQL block.
- `Unrecognized name: year`: compute year from date in SQL (`EXTRACT(YEAR FROM date)`).

## Notes

- Keep only one Airflow runtime mode at a time (`standalone` or separate scheduler/api-server), not both.
- Local Spark output is intentionally generated into `data/processed/all_years` and should not be committed.
