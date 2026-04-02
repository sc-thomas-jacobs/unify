from pathlib import Path
from typing import Any
import yaml
from dataclasses import dataclass
from typing import Callable, Any, Dict, Tuple


# Constants
CSV_FILE_EXTENSION: str = ".csv"

Parameter = Tuple[type, Any]

Validator = Callable[[Any, str], Any]

SchemaEntry = Tuple[type,str, Validator]

class JobValidationException(Exception):
    
    def __init__(self, *args):
        super().__init__(*args)


def validate_non_empty_str(string, label) -> str:
    # Remove any leading and trailing whitespace from the string.
    s = str(string).strip()
    if not string:
        raise JobValidationException(f"'{label}' must be a non-empty string")
    return string

def validate_directory(path: Path, label):
    if not path.is_dir():
        raise JobValidationException(f"'{label}' must be an existing directory: {path}")
    return path

def validate_file(path: Path, label):
    if not path.is_file():
        raise JobValidationException(f"'{label}' must be an existing file: {path}")
    return path

def validate_csv(path: Path, label):
    if not (path.is_file() and path.suffix.lower() == CSV_FILE_EXTENSION):
        raise JobValidationException(f"'{label}' must be an valid csv file: {path}")
    return path

JOB_SCHEMA: Dict[str, SchemaEntry] = {
    "name": (str,"name", validate_non_empty_str),
    "output": (Path,"output", validate_directory),
    "data": (Path, "data", validate_csv),
    "template": (Path,"template", validate_file),
}

def safe_cast(value: Any, value_type: type, default=None) -> type | None:
    try:
        return value_type(value)
    
    except (ValueError, TypeError) as exception:
        return None
        
@dataclass
class Job:
    name: str
    output: Path
    data: Path
    template: Path


def get_raw_job(configuration: dict):
    
    validated = {}
    
    # Extract each of the values from mandatory fields defined in the job schema.
    for key, (value_type, label, validator) in JOB_SCHEMA.items():
        
        # If the configuration does not define the key, then it is missing a mandatory field.
        if key not in configuration:
            raise JobValidationException(f"The YAML file is missing the required field: '{key}'")
        
        # Cast the value defined in the YAML according to the expected type.
        casted_value: Any | None = safe_cast(configuration[key], value_type)
        
        print(f"Label: {label}, value: {casted_value}")
        
        if casted_value is None:
            raise JobValidationException("The field {key} is not the expected value type ({value_type})")
        
        try:
            validated[key] = validator(casted_value, label)
        except JobValidationException as exception:
            raise exception
            

    return validated


def get_raw_yaml_jobs(yaml_file: Path) -> list[Any]:
    jobs: list[Job] = []

    if not yaml_file.exists():
        raise FileNotFoundError(f"YAML config not found: {yaml_file}")

    # Use safe_load to avoid arbitrary YAML execution.
    with yaml_file.open("r", encoding="utf-8") as buffer:
        try:
            document = yaml.safe_load(buffer) or {}
        except yaml.YAMLError as exception:
            raise ValueError(f"Invalid YAML format in {yaml_file}: {exception}")

    raw_jobs = document.get("jobs", [])
    if not isinstance(raw_jobs, list):
        raise ValueError("'jobs' must be a list in YAML config.")
    
    return raw_jobs
