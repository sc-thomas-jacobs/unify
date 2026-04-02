from pathlib import Path
from typing import Any, Optional
import typer
import merge
import pandas
import os
from jobs import get_raw_job, get_raw_yaml_jobs


# ========== Constants ========== 
VERSION: str = "v1.0"
AUTHOR: str = "Systems Team, Schools' Choice"
LAST_UPDATE: str = "20/02/2026"
TITLE: str = "Mail Merge Application"
  
  
# ========== Global Variables ========== 
application: typer.Typer = typer.Typer()


# ========== Methods ========== 
def process_merge(template: Path, dataset: Path, output: Path, group: str | None, prefix: str | None) -> None:
    # Step 1: Validate all inputs up front.
    if not os.path.isdir(output):
        raise Exception(f"Output location is not a directory: {output}")

    if not os.path.isfile(dataset):
        raise Exception(f"Dataset file does not exist: {dataset}")

    if not os.path.isfile(template):
        raise Exception(f"Template file does not exist: {template}")


    # Step 2: Load dataset.
    try:
        dataframe: pandas.DataFrame = merge.load_csv_dataframe(dataset)
    except Exception as exception:
        typer.secho(f"Error loading dataset: {exception}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)


    # Step 3: Generate documents.
    try:
        merge.generate_documents(dataframe, template, output, grouping_column=group, prefix=prefix)
        
    except Exception as exception:
        typer.secho(f"Error loading dataset: {exception}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)



@application.command()
def mailmerge(
    template_path: str = typer.Argument(..., help="Path to the Word template (.docx)"), 
    data_path: str = typer.Argument(..., help="Path to the Excel dataset (.xlsx)"), 
    output_directory: Optional[str] = typer.Option(None, help="Directory to where files will be written"), 
    group_by: Optional[str] = typer.Option(None, help="Column to group documents by"),  
    prefix: Optional[str] = typer.Option(None, help="Filename prefix for generated documents")
    ) -> None:
    
    try:
        process_merge(Path(template_path), Path(data_path), Path(output_directory), group_by, prefix)
        
    except Exception as exception:
        typer.secho(f"Error instigating document merge: {exception}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
        
    typer.secho(f"Document merge complete. Files are available at the directory: {output_directory}",fg=typer.colors.GREEN)




@application.command()
def run_jobs(yaml_file: str = typer.Argument(..., help="Path to the YAML filr (.yaml)")):
    
    resources: list[Any] = []
    
    # Step 1: Gather the yaml jobs into a list of dictonaries.
    try:
        resources = get_raw_yaml_jobs(Path(yaml_file))
    
    except Exception as exception:
        typer.secho(f"Error instigating document merge: {exception}", fg=typer.colors.RED, err=True)
        raise typer.Exit(code=1)
    
    # Step 2: Process each of the yaml jobs.
    for resource in resources:
        try:
            raw_job = get_raw_job(resource)
            process_merge(raw_job["template"], raw_job["data"],raw_job["output"], "SCHOOL", "")
            typer.secho(f"Document merge complete. Files are available at the directory: {raw_job["output"]}",fg=typer.colors.GREEN)

            # Go through each job.
        except Exception as exception:
            typer.secho(f"Error instigating document merge: {exception}", fg=typer.colors.RED, err=True)
            raise typer.Exit(code=1)


@application.command()
def last_update() -> None:
    typer.echo(LAST_UPDATE)
    
@application.command()
def author() -> None:
    typer.echo(AUTHOR)
    
@application.command()
def title() -> None:
    typer.echo(TITLE)


# ========== Application End Point ========== 
if __name__ == "__main__":
    application()