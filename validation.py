from pathlib import Path
from exception import JobValidationException


# ---- Constants ----
CSV_FILE_EXTENSION: str = ".csv"


# ---- Functions ----
def validate_non_empty_str(string, label) -> str:
    # Remove any leading and trailing whitespace from the string.
    normalised_string = str(string).strip()
    
    if not normalised_string:
        raise JobValidationException(f"'{label}' must be a non-empty string")
    
    return normalised_string


def validate_directory(path: Path, label):
    if not path.is_dir():
        raise JobValidationException(f"'{label}' must be an existing directory: {path}")
    return path


def validate_file(path: Path, label):
    """
        Accepts a path leading to a valid file of any file type.
    """
    
    if not path.is_file():
        raise JobValidationException(f"'{label}' must be an existing file: {path}")
    return path


def validate_csv(path: Path, label):
    """
        Accepts a path leading to a valid csv file.
    """
    
    if not (path.is_file() and path.suffix.lower() == CSV_FILE_EXTENSION):
        raise JobValidationException(f"'{label}' must be an valid csv file: {path}")
    return path