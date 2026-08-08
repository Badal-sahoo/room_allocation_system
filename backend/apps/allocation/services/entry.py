"""Data entry: ingest allocation requests from an uploaded Excel file."""
import pandas as pd
from django.db import transaction

from apps.scheduler.models import Slot
from apps.allocation.models import AllocationRequest, Allocation

REQUIRED_COLUMNS = {"Course Code", "Course Name", "Section", "Strength", "Slot"}
required_fields = ["Course Code", "Course Name", "Section", "Strength", "Slot"]


@transaction.atomic
def import_excel(file):
    Allocation.objects.all().delete()
    AllocationRequest.objects.all().delete()
    df = pd.read_excel(file)

    missing_colums = REQUIRED_COLUMNS - set(df.columns)
    if missing_colums:
        raise ValueError(f"missing columns: {list(missing_colums)}")

    objects = []
    errors = []

    for index, row in df.iterrows():

        missing = []
        for field in required_fields:
            if pd.isna(row[field]) or str(row[field]).strip() == "":
                missing.append(field)
        if missing:
            errors.append({
                "row": index + 2,
                "message": f"Missing fields: {', '.join(missing)}"
            })
            continue

        try:
            slot = Slot.objects.get(slot_code=str(row["Slot"].strip()))
        except Slot.DoesNotExist:
            errors.append({
                "row": index + 2,
                "slot": row["Slot"],
                "message": "invalid slot"
            })
            continue

        objects.append(AllocationRequest(
            course_code=str(row["Course Code"]).strip(),
            course_name=str(row["Course Name"]).strip(),
            section=str(row["Section"]).strip(),
            strength=int(row["Strength"]),
            slot=slot
        ))

    AllocationRequest.objects.bulk_create(objects)

    return {
        "inserted_rows": len(objects),
        "failed_rows": len(errors),
        "errors": errors
    }
