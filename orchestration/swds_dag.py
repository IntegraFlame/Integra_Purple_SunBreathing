import os
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

try:
    from airflow import DAG  # type: ignore[import-not-found]
    from airflow.models import Variable  # type: ignore[import-not-found]
    from airflow.providers.google.cloud.operators.dataflow import (  # type: ignore[import-not-found]
        DataflowCreatePythonJobOperator,
    )

    AIRFLOW_AVAILABLE = True
except ImportError:
    AIRFLOW_AVAILABLE = False

    class Variable:  # type: ignore[no-redef]
        """Local sovereign fallback when Cloud Composer / Apache Airflow is not installed."""

        @staticmethod
        def get(key: str, default_var: Optional[str] = None) -> Optional[str]:
            env_key = f"AIRFLOW_VAR_{key.upper()}"
            return os.environ.get(env_key, default_var)

    class DAG:  # type: ignore[no-redef]
        """Lightweight DAG descriptor shim preserving metadata and task registration locally."""

        def __init__(
            self,
            dag_id: str,
            default_args: Optional[Dict[str, Any]] = None,
            description: str = "",
            schedule_interval: str = "@daily",
            start_date: Optional[datetime] = None,
            catchup: bool = False,
            tags: Optional[List[str]] = None,
        ):
            self.dag_id = dag_id
            self.default_args = default_args or {}
            self.description = description
            self.schedule_interval = schedule_interval
            self.start_date = start_date
            self.catchup = catchup
            self.tags = tags or []
            self.tasks: List[Any] = []

        def __enter__(self) -> "DAG":
            DAG._active_context = self  # type: ignore[attr-defined]
            return self

        def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
            DAG._active_context = None  # type: ignore[attr-defined]

    class DataflowCreatePythonJobOperator:  # type: ignore[no-redef]
        """Local sovereign operator descriptor shim bridging to `pipelines/swds_pipeline.py`."""

        def __init__(
            self,
            task_id: str,
            py_file: str,
            job_name: str,
            options: Optional[Dict[str, Any]] = None,
            location: str = "us-central1",
            wait_until_finished: bool = True,
        ):
            self.task_id = task_id
            self.py_file = py_file
            self.job_name = job_name
            self.options = options or {}
            self.location = location
            self.wait_until_finished = wait_until_finished
            active_dag = getattr(DAG, "_active_context", None)
            if active_dag is not None:
                active_dag.tasks.append(self)


default_args = {
    'owner': 'integra',
    'depends_on_past': False,
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

PROJECT_ID = Variable.get("gcp_project", default_var="integra-project")
REGION = Variable.get("gcp_region", default_var="us-central1")
BUCKET = Variable.get("gcs_bucket", default_var="integra-hoard-bucket")

# The DAG corresponds to the Slow-Wave Deep Sleep (SWDS) Cycle
with DAG(
    'swds_cycle_dag',
    default_args=default_args,
    description='Automates the Slow-Wave Deep Sleep (SWDS) Cycle processing The Hoard data',
    schedule_interval='@daily',
    start_date=datetime(2026, 9, 1),
    catchup=False,
    tags=['job:datacloud:antigravity', 'integra-os', 'swds'],
) as dag:

    # Path to the Dataflow/Local SWDS pipeline script (Cloud Composer GCS mount when deployed, local Homebase otherwise)
    _composer_script = '/home/airflow/gcs/data/pipelines/swds_pipeline.py'
    _local_script = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'pipelines', 'swds_pipeline.py'))
    pipeline_script = _composer_script if os.path.exists('/home/airflow/gcs/data') else _local_script

    # Task to trigger the Phoenix Engine Dataflow pipeline
    run_phoenix_engine = DataflowCreatePythonJobOperator(
        task_id='run_phoenix_engine_swds',
        py_file=pipeline_script,
        job_name='swds-phoenix-engine-{{ ds_nodash }}',
        options={
            'input': f'gs://{BUCKET}/The Hoard/*.json',
            'output_table': f'{PROJECT_ID}:integra_memory.archived_hoard',
            'project': PROJECT_ID,
            'region': REGION,
            'temp_location': f'gs://{BUCKET}/temp/',
            'runner': 'DataflowRunner',
        },
        location=REGION,
        wait_until_finished=True,
    )

    run_phoenix_engine
