import sys
from pathlib import Path

import dagster as dg
import dlt
from dagster_dbt import DbtCliResource, DbtProject, dbt_assets
from dagster_dlt import DagsterDltResource, dlt_assets


# Ett steg upp från orchestration till projektroten
PROJECT_DIR = Path(__file__).resolve().parents[1]


# Importerar dlt källorna från data_extract_load
sys.path.insert(0, str(PROJECT_DIR / "data_extract_load"))
from swedavia import swedavia_source
from wikipedia import wikipedia_source


dlt_resource = DagsterDltResource()

@dlt_assets(
    dlt_source=swedavia_source(),
    dlt_pipeline=dlt.pipeline(
        pipeline_name="swedavia_flights",
        dataset_name="staging",
        destination="snowflake",
    
    ),
)
def dlt_swedavia(context: dg.AssetExecutionContext, dlt: DagsterDltResource):
    yield from dlt.run(context=context)


@dlt_assets(
    dlt_source=wikipedia_source(),
    dlt_pipeline=dlt.pipeline(
        pipeline_name="wikipedia_reference",
        dataset_name="staging",
        destination="snowflake",
    ),
)
def dlt_wikipedia(context: dg.AssetExecutionContext, dlt: DagsterDltResource):
    yield from dlt.run(context=context)

dbt_project = DbtProject(
    project_dir=PROJECT_DIR / "data_transformation",
    profiles_dir=Path.home() / ".dbt",
)
dbt_resource = DbtCliResource(project_dir=dbt_project)
dbt_project.prepare_if_dev() # Säkerställer att manifest.json finns i dev


@dbt_assets(manifest=dbt_project.manifest_path)
def dbt_models(context: dg.AssetExecutionContext, dbt: DbtCliResource):
    yield from dbt.cli(["build"], context=context).stream()


job_dlt = dg.define_asset_job("job_dlt", selection=dg.AssetSelection.assets(dlt_swedavia, dlt_wikipedia))
job_dbt = dg.define_asset_job("job_dbt", selection=dg.AssetSelection.key_prefixes("warehouse", "marts"))



schedule_dlt = dg.ScheduleDefinition(
    job=job_dlt,
    cron_schedule="0 6 * * *", # Kör varje dag kl 06:00 UTC
)

# Kör dbt när nya flyg har laddats
@dg.asset_sensor(
    asset_key=dg.AssetKey("dlt_swedavia_source_swedavia_flights_resource"),
    job_name="job_dbt"
)
def dlt_load_sensor():
    yield dg.RunRequest()




defs = dg.Definitions(
    assets=[dlt_swedavia, dlt_wikipedia, dbt_models],
    resources={"dlt": dlt_resource, "dbt": dbt_resource},
    jobs=[job_dlt, job_dbt],
    schedules=[schedule_dlt],
    sensors=[dlt_load_sensor],
)