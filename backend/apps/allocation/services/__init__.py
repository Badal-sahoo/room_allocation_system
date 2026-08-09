"""Allocation services package.

Split into three modules and re-exported here so existing imports such as
``from apps.allocation.services import import_excel, run_allocation`` keep working:

  * entry      - ingest allocation requests from an uploaded Excel file
  * allocation - assign rooms to those requests
  * download   - build the downloadable timetable / allocation Excel files
"""
from .entry import import_excel, REQUIRED_COLUMNS, required_fields
from .allocation import (
    is_first_year,
    room_allocation,
    run_allocation,
)
from .download import (
    generate_timetable_excel,
    generate_timetable_excel2,
    generate_timetable_excel3,
)

__all__ = [
    "import_excel",
    "REQUIRED_COLUMNS",
    "required_fields",
    "is_first_year",
    "room_allocation",
    "run_allocation",
    "generate_timetable_excel",
    "generate_timetable_excel2",
    "generate_timetable_excel3",
]
