from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.utils.task_group import TaskGroup

default_args = {
    'owner': 'data_engineer',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    dag_id='olist_medallion_pipeline',
    default_args=default_args,
    description='Medallion Architecture Pipeline for Olist Data (Data Lake -> Bronze -> Silver -> Gold)',
    schedule_interval=None,
    start_date=datetime(2023, 1, 1),
    catchup=False,
    tags=['olist', 'medallion', 'etl', 'dbt'],
) as dag:

    with TaskGroup("1_Extract_DataLake", tooltip="Download Raw Data from Kaggle") as extract_group:
        download_data = BashOperator(
            task_id='download_raw_data',
            bash_command='cd /opt/airflow && python dags/scripts/download_raw_data.py'
        )

    with TaskGroup("2_Load_Bronze", tooltip="Load Raw CSVs to PostgreSQL Bronze Schema using Polars") as bronze_group:
        load_bronze = BashOperator(
            task_id='load_bronze_layer',
            bash_command='cd /opt/airflow && python dags/scripts/load_bronze.py'
        )

    with TaskGroup("3_Transform_Silver_dbt", tooltip="Clean, standardize and type data into Silver Schema using dbt") as silver_group:
        dbt_silver = BashOperator(
            task_id='dbt_run_silver',
            bash_command='cd /opt/airflow/transformation && DBT_LOG_PATH=/tmp/dbt_logs DBT_TARGET_PATH=/tmp/dbt_target dbt run --select silver --profiles-dir .',
        )

    with TaskGroup("4_Model_Gold_dbt", tooltip="Run dbt dimensional models in Gold Schema") as gold_group:
        dbt_gold = BashOperator(
            task_id='dbt_run_gold',
            bash_command='cd /opt/airflow/transformation && DBT_LOG_PATH=/tmp/dbt_logs DBT_TARGET_PATH=/tmp/dbt_target dbt run --select gold --profiles-dir .',
        )

    with TaskGroup("5_Quality_Tests_dbt", tooltip="Run declarative data quality tests in dbt") as test_group:
        dbt_tests = BashOperator(
            task_id='dbt_test_models',
            bash_command='cd /opt/airflow/transformation && DBT_LOG_PATH=/tmp/dbt_logs DBT_TARGET_PATH=/tmp/dbt_target dbt test --profiles-dir .',
        )

    # Define DAG Dependencies
    extract_group >> bronze_group >> silver_group >> gold_group >> test_group
