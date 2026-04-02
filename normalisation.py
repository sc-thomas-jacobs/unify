import pandas

# ---- Constants ----
REGEX_BOUNDARY_SPACES: str = r"\s+"

# ---- Functions ----

def normalise_headers(data_frame: pandas.DataFrame) -> pandas.DataFrame:
    if not isinstance(data_frame, pandas.DataFrame):
        raise TypeError("Expected a pandas DataFrame")
    
    data_frame.columns = (
        data_frame.columns
        .str.strip() # Remove the leading and trailing whitespaces.
        .str.upper()
        .str.replace(REGEX_BOUNDARY_SPACES, "_", regex=True) # Replace each space between boundaries with an underscore.
    )
    return data_frame

def normalise_missing_values(data_frame: pandas.DataFrame) -> pandas.DataFrame:
    if not isinstance(data_frame, pandas.DataFrame):
        raise TypeError("Expected a pandas DataFrame")
    
    # Convert all columns to object dtype so they can hold None.
    return data_frame.astype(object).where(pandas.notnull(data_frame), None)