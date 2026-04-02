import logging
from pathlib import Path
import pandas as pd
from docxtpl import DocxTemplate, InlineImage # Done.
from docx import Document # Done.
from docx.shared import Mm # Done.
from docxcompose.composer import Composer # Done.
from io import BytesIO
import normalisation

logging.basicConfig(level=logging.INFO)


# ---- Constants ----
STARTING_INDEX: int = 0
GROUP_NAME_KEY: str = "group_name"


# ---- Functions ----
def load_csv_dataframe(file_path: Path) -> pd.DataFrame:
    """
    Loads Excel data from the specified file path.

    Args:
        file_path (Path): Path to the Excel file.

    Raises:
        RuntimeError: If loading the Excel file fails.

    Returns:
        pd.DataFrame | Exception: DataFrame containing the Excel data or an Exception if loading fails.
    """
    
    
    try:
        # Load and normalise the Excel dataset.
        data_frame: pd.DataFrame = pd.read_csv(file_path)
        data_frame = normalisation.normalise_headers(data_frame)
        data_frame = normalisation.normalise_missing_values(data_frame)
        
        logging.debug("Loaded data: %s", data_frame.to_dict()) 
        return data_frame
    
    except Exception as exception:
        raise RuntimeError(f"Failed to load the Excel dataset from {file_path}: {exception}")


def generate_documents(data_frame: pd.DataFrame, template_path: Path, output_path: Path, grouping_column: str | None = None, prefix: str = "") -> None:
    """
    Generates documents by merging data into a Word template, grouped by a specified column.

    Args:
        data (_type_): Data to merge into the template.
        template_path (_type_): Path to the Word template.
        output_path (_type_): Path to save the generated documents.
        grouping_column (_type_): Column name to group data by.

    Raises:
        RuntimeError: If document generation fails for any group.
        RuntimeError: If template loading fails.
        RuntimeError: If rendering a record fails.

    Returns:
        None | Exception: None if successful, or an Exception if an error occurs.
    """
    
    if len(data_frame.columns) <= 0:
        return
    
    # Firstly, ensure the grouping column exists within the data set.
    if grouping_column is None or grouping_column not in data_frame.columns:
        grouping_column = data_frame.columns[0]
    
    for group_name in data_frame[grouping_column].unique():
        # Filter data for the current group.
        group_data = data_frame[data_frame[grouping_column] == group_name]

        composer: Composer | None = None
        
        # Process each record in the group.
        for index, record in enumerate(group_data.itertuples(index=False)):
            try:
                # Render the document for the current record.
                template_document = DocxTemplate(template_path)
                
                # Prepare context for rendering.
                context: dict[str, object]  = dict(zip(group_data.columns, record))
                context[GROUP_NAME_KEY] = group_name
                template_document.render(context)

                # Save rendered document to a BytesIO buffer to avoid file I/O.
                rendered_buffer = BytesIO()
                template_document.save(rendered_buffer)
                rendered_buffer.seek(STARTING_INDEX)
                rendered_document = Document(rendered_buffer)
                
                # If this is the first record, initialise the composer with the base document.
                if composer is None:
                    composer = Composer(rendered_document)
                    
                # Otherwise, append the rendered document.
                else:
                    composer.append(rendered_document)
            
            except Exception as e:
                # Log and raise error if rendering fails.
                logging.exception("Failed to render record %s in group %s", record, group_name)                
                raise RuntimeError(f"Failed to render record {record} in group {group_name}: {e}")

        try:
            if composer is None:
                return
                
            output_path.mkdir(parents=True, exist_ok=True)
            output_filename = output_path / f"{prefix}{group_name}.docx"
            composer.save(output_filename)
            
            logging.info("Saved document: %s", output_filename)
        except Exception as e:
            # Log and raise error if saving fails.
            logging.exception(f"Failed to save output for group {group_name}: {e}")                
            raise RuntimeError(f"Failed to save output for group {group_name}: {e}")