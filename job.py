from dataclasses import dataclass
from pathlib import Path
import pandas


@dataclass
class Job:
    # Instance Fields:
    name: str | None
    data: pandas.DataFrame
    output: Path
    template: Path
    prefix: str | None
    group: str | None