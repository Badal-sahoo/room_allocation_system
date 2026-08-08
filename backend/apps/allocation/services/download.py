"""Downloads: build the timetable / allocation Excel exports from allocations."""
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from apps.scheduler.models import Slot, SlotSchedule
from apps.infrastructure.models import Room
from apps.allocation.models import AllocationRequest, Allocation, TheoryRoomLabCourse


def theory_room_lab_slots():
    """Practical slot codes belonging to TheoryRoomLabCourse (special) courses.
    These are rendered in the lecture-hall tables under their theory slots, so they
    are dropped from the lab tables' columns.
    """
    special_courses = TheoryRoomLabCourse.objects.values_list("course_code", flat=True)
    return set(
        AllocationRequest.objects
        .filter(course_code__in=special_courses)
        .values_list("slot_id", flat=True)
    )


def theory_room_lab_slot_map():
    """Maps each TheoryRoomLabCourse practical slot to the theory slot codes sharing
    its (day, period) cells (the opposite-sequence theory slots, e.g. PI -> [TK, TL]).
    A special lab is allocated to a lecture hall across those theory slots, so the
    timetable matrices render it under those theory-slot columns rather than a
    separate practical column.
    """
    special_slots = theory_room_lab_slots()
    if not special_slots:
        return {}

    slot_times = {}
    for s in SlotSchedule.objects.all():
        slot_times.setdefault(s.slot_code_id, set()).add((s.day_of_week, s.period_number_id))
    theory_codes = list(Slot.objects.filter(slot_type="Theory").values_list("slot_code", flat=True))

    mapping = {}
    for practical in special_slots:
        ptimes = slot_times.get(practical, set())
        mapping[practical] = [t for t in theory_codes if slot_times.get(t, set()) & ptimes]
    return mapping


def room_slot_course_index():
    """(room_id, slot_code) -> "COURSE | SECTION" for the whole-week Rooms x Slots grid.

    A special theory-room-lab practical that landed in a lecture hall is rendered onto
    each of its corresponding theory slots (e.g. PI -> TK, TL), so it shows in the
    lecture-hall tables under those theory-slot columns. Every other allocation — a
    normal lab that merely shares the slot, or a special course that fell back to a lab
    room — maps to its own slot so it shows under its practical column in the lab tables.

    Because this view has no day axis, one hall can serve two special labs at different
    day-cells that fall under the same theory slot (a Monday PI and a Tuesday PJ both map
    to TK); both are listed in the single cell, joined with ' / '.
    """
    special_map = theory_room_lab_slot_map()
    cell = {}  # (room_id, slot) -> list of distinct labels
    for alloc in Allocation.objects.select_related("request__slot", "room"):
        label = f"{alloc.request.course_code} | {alloc.request.section}"
        slot_code = alloc.request.slot.slot_code
        if alloc.room.room_type == "Lecture Hall" and special_map.get(slot_code):
            targets = special_map[slot_code]
        else:
            targets = [slot_code]
        for target in targets:
            labels = cell.setdefault((alloc.room_id, target), [])
            if label not in labels:
                labels.append(label)
    return {key: " / ".join(sorted(labels)) for key, labels in cell.items()}


def room_day_slot_course_index():
    """(room_id, day, slot_code) -> "COURSE | SECTION" for the per-day matrix.

    Unlike the whole-week index, this places each allocation on the exact days it
    actually meets. A special theory-room-lab practical in a lecture hall is placed at
    its own (day, period) cells, under the theory slot occupying that cell in the
    opposite sequence (e.g. PN meets Tue P2,P3 -> shown Tuesday under TC, TD only, not
    on other days those theory slots happen to recur). Every other allocation is placed
    under its own slot on each day that slot is scheduled.
    """
    # slot_code -> [(day, period), ...]
    slot_cells = {}
    # (day, period) -> the theory slot scheduled at that cell (opposite sequence)
    theory_at_cell = {}
    for s in SlotSchedule.objects.select_related("slot_code"):
        slot_cells.setdefault(s.slot_code_id, []).append((s.day_of_week, s.period_number_id))
        if s.slot_code.slot_type == "Theory":
            theory_at_cell[(s.day_of_week, s.period_number_id)] = s.slot_code_id

    special = theory_room_lab_slots()

    index = {}
    for alloc in Allocation.objects.select_related("request__slot", "room"):
        label = f"{alloc.request.course_code} | {alloc.request.section}"
        slot_code = alloc.request.slot.slot_code
        special_hall = alloc.room.room_type == "Lecture Hall" and slot_code in special
        for (day, period) in slot_cells.get(slot_code, []):
            # a special hall lab shows under the theory slot at its cell; else its own slot
            column = theory_at_cell.get((day, period)) if special_hall else slot_code
            if column:
                index[(alloc.room_id, day, column)] = label
    return index


def fetch_timetable_data():
    DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

    theory_rooms = list(Room.objects.filter(room_type="Lecture Hall").order_by("room_id"))
    lab_rooms    = list(Room.objects.filter(room_type="Lab").order_by("room_id"))

    day_slots = {day: {"theory": {}, "practical": {}} for day in DAYS}
    for schedule in (SlotSchedule.objects.filter(day_of_week__in=DAYS).select_related("slot_code")):
        slot   = schedule.slot_code
        bucket = "theory" if slot.slot_type == "Theory" else "practical"
        day_slots[schedule.day_of_week][bucket].setdefault(slot.slot_code, True)
        """
        {
            "Monday": {
                "theory": {
                    "A1": True,
                    "B1": True
                },
                "practical": {
                    "L1": True
                }
            },
        }
        """

    day_index = room_day_slot_course_index()
    """
    {
        ("LH101", "Monday", "A1"): "CS101",
        ("LH101", "Monday", "B1"): "CS102",
    }
    """

    def build_rows(rooms, slot_codes, day):
        """Produces row dicts from memory; no DB access.
        {
            "room_id": "LH101",
            "capacity": 120,

            "courses": {
                "A1": "CS101",
                "B1": "CS102"
            }
        }
        """
        for room in rooms:
            yield {
                "room_id":  room.room_id,
                "capacity": room.max_capacity,
                "courses": {
                    sc: day_index[(room.room_id, day, sc)]
                    for sc in slot_codes
                    if (room.room_id, day, sc) in day_index
                },
            }



    for day in DAYS:
        theory_slots    = list(day_slots[day]["theory"])
        practical_slots = list(day_slots[day]["practical"])
        yield {
            "day": day.upper(),
            "theory":    {"title": "Rooms", "slots": theory_slots,    "rows": build_rows(theory_rooms, theory_slots, day)},
            "practical": {"title": "Labs",  "slots": practical_slots, "rows": build_rows(lab_rooms,    practical_slots, day)},
        }

"""
Generator function.

`yield` returns one room row at a time instead of building a complete list.

build_rows(...) returns a generator object. When the Django template
iterates over `day.theory.rows`, Python internally calls `next()`
repeatedly until StopIteration is raised.

This keeps memory usage low and allows rows to be generated lazily
using O(1) lookups from the precomputed room_slot_course index.
"""


# ==========================================
# 2. PRESENTATION & STYLING SECTION
# ==========================================

def generate_timetable_excel():
    output = BytesIO()
    wb = Workbook()
    ws = wb.active
    ws.title = "Timetable"

    # ── Column widths ─────────────────────────────────────────────────────────
    ws.column_dimensions['A'].width = 18
    ws.column_dimensions['B'].width = 12
    for col_letter in "CDEFGHIJK":
        ws.column_dimensions[col_letter].width = 16

    # ── Style objects — constructed once, shared across every cell ────────────
    _center   = Alignment(horizontal="center", vertical="center")
    _border   = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'),  bottom=Side(style='thin')
    )
    _day_font  = Font(color="FFFFFF", bold=True, size=14)
    _day_fill  = PatternFill(start_color="ED7D31", end_color="ED7D31", fill_type="solid")
    _hdr_font  = Font(color="FFFFFF", bold=True, size=12)
    _hdr_fill  = PatternFill(start_color="ED7D31", end_color="ED7D31", fill_type="solid")
    _room_fill = PatternFill(start_color="A9D18E", end_color="A9D18E", fill_type="solid")
    _course_fill = PatternFill(start_color="9DC3E6", end_color="9DC3E6", fill_type="solid")

    def style_cell(cell, font=None, fill=None):
        if font: cell.font = font
        if fill: cell.fill = fill
        cell.alignment = _center
        cell.border    = _border

    def render_table(start_row, table_data):
        slots = table_data["slots"]
        if not slots:
            return start_row

        # ── Pre-built slot→column dict: O(1) lookup replaces O(S) slots.index() ──
        slot_to_col = {sc: idx + 3 for idx, sc in enumerate(slots)}

        # Header row
        style_cell(ws.cell(row=start_row, column=1, value=table_data["title"]), font=_hdr_font, fill=_hdr_fill)
        style_cell(ws.cell(row=start_row, column=2, value="Capacity"),           font=_hdr_font, fill=_hdr_fill)
        for sc, col in slot_to_col.items():
            style_cell(ws.cell(row=start_row, column=col, value=sc), font=_hdr_font, fill=_hdr_fill)

        cur = start_row + 1

        for row_data in table_data["rows"]:
            courses = row_data["courses"]
            # Single-pass write — no pre-fill pass, no double writes
            style_cell(ws.cell(row=cur, column=1, value=row_data["room_id"]),  fill=_room_fill)
            style_cell(ws.cell(row=cur, column=2, value=row_data["capacity"]), fill=_room_fill)
            for sc, col in slot_to_col.items():
                style_cell(ws.cell(row=cur, column=col, value=courses.get(sc, "")), fill=_course_fill)
            cur += 1

        return cur + 2

    # ── Main render loop ──────────────────────────────────────────────────────
    cur = 1
    for day_data in fetch_timetable_data():
        ws.merge_cells(start_row=cur, start_column=1, end_row=cur, end_column=6)
        day_cell           = ws.cell(row=cur, column=1, value=day_data["day"])
        day_cell.font      = _day_font
        day_cell.fill      = _day_fill
        day_cell.alignment = _center

        cur += 2
        cur = render_table(cur, day_data["theory"])
        cur = render_table(cur, day_data["practical"])
        cur += 2

    wb.save(output)
    output.seek(0)
    return output


def generate_timetable_excel2():
    output = BytesIO()
    wb = Workbook()
    ws = wb.active
    ws.title = "Allocation Report"

    headers = [
        "Course Code",
        "Course Name",
        "Section",
        "Strength",
        "Slot",
        "Room",
        "Capacity",
    ]

    widths = {
        "A": 18,
        "B": 35,
        "C": 14,
        "D": 12,
        "E": 12,
        "F": 14,
        "G": 12,
    }
    for column, width in widths.items():
        ws.column_dimensions[column].width = width

    _center = Alignment(horizontal="center", vertical="center")
    _left = Alignment(horizontal="left", vertical="center")
    _border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin")
    )
    _hdr_font = Font(color="FFFFFF", bold=True, size=12)
    _hdr_fill = PatternFill(start_color="ED7D31", end_color="ED7D31", fill_type="solid")
    _course_fill = PatternFill(start_color="D9EAF7", end_color="D9EAF7", fill_type="solid")
    _room_fill = PatternFill(start_color="E2F0D9", end_color="E2F0D9", fill_type="solid")

    def style_cell(cell, font=None, fill=None, alignment=None):
        if font:
            cell.font = font
        if fill:
            cell.fill = fill
        cell.alignment = alignment or _center
        cell.border = _border

    for col, header in enumerate(headers, start=1):
        style_cell(ws.cell(row=1, column=col, value=header), font=_hdr_font, fill=_hdr_fill)

    allocations = (
        Allocation.objects
        .select_related("request__slot", "room")
        .order_by("request__slot__slot_code", "room__room_id", "request__course_code", "request__section")
    )

    for row_num, allocation in enumerate(allocations, start=2):
        request = allocation.request
        room = allocation.room
        values = [
            request.course_code,
            request.course_name,
            request.section,
            request.strength,
            request.slot.slot_code,
            room.room_id,
            room.max_capacity,
        ]

        for col, value in enumerate(values, start=1):
            fill = _room_fill if col in (6, 7) else _course_fill
            alignment = _left if col == 2 else _center
            style_cell(ws.cell(row=row_num, column=col, value=value), fill=fill, alignment=alignment)

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    wb.save(output)
    output.seek(0)
    return output


def generate_timetable_excel3():
    """Combined (all days) view: three tables — LA, LA II, Lab — rooms as rows and
    slots as columns. LA and LA II (lecture halls) show theory slots; Lab shows
    practical slots. This works because an allocation is per slot (not per day),
    so a room is fixed for a given slot the whole week. Empty cell = room free.
    """
    output = BytesIO()
    wb = Workbook()
    ws = wb.active
    ws.title = "Rooms x Slots"

    _center = Alignment(horizontal="center", vertical="center")
    _border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin"),
    )
    _title_font = Font(color="FFFFFF", bold=True, size=13)
    _title_fill = PatternFill(start_color="ED7D31", end_color="ED7D31", fill_type="solid")
    _hdr_font = Font(color="FFFFFF", bold=True, size=11)
    _hdr_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    _room_fill = PatternFill(start_color="A9D18E", end_color="A9D18E", fill_type="solid")
    _course_fill = PatternFill(start_color="D9EAF7", end_color="D9EAF7", fill_type="solid")

    def style_cell(cell, font=None, fill=None):
        if font:
            cell.font = font
        if fill:
            cell.fill = fill
        cell.alignment = _center
        cell.border = _border

    # Slot columns per building type: lecture halls -> theory, labs -> practical.
    theory_slots = list(
        Slot.objects.filter(slot_type="Theory").order_by("slot_code").values_list("slot_code", flat=True)
    )
    practical_slots = list(
        Slot.objects.filter(slot_type__startswith="Practical").order_by("slot_code").values_list("slot_code", flat=True)
    )

    # (room_id, slot_code) -> "COURSE | SECTION". Special theory-room-lab practicals
    # are mapped onto their corresponding theory slots, so they fill the LA / LA II
    # theory columns (e.g. PI -> TK, TL) instead of needing a separate column.
    room_slot_course = room_slot_course_index()

    # Column widths (enough for the widest table)
    ws.column_dimensions["A"].width = 14
    for i in range(max(len(theory_slots), len(practical_slots))):
        ws.column_dimensions[get_column_letter(i + 2)].width = 15

    buildings = [
        ("LA", "LA", theory_slots),
        ("LA II", "LAII", theory_slots),
        ("Lab", "LAB", practical_slots),
    ]

    cur = 1
    for title, building, slot_codes in buildings:
        rooms = list(Room.objects.filter(building=building).order_by("room_id"))
        n_cols = len(slot_codes) + 1

        # Building title (merged across the whole table)
        ws.merge_cells(start_row=cur, start_column=1, end_row=cur, end_column=n_cols)
        title_cell = ws.cell(row=cur, column=1, value=title)
        title_cell.font = _title_font
        title_cell.fill = _title_fill
        title_cell.alignment = _center
        cur += 1

        # Header row: Room + this building's slots
        style_cell(ws.cell(row=cur, column=1, value="Room"), font=_hdr_font, fill=_hdr_fill)
        for j, sc in enumerate(slot_codes, start=2):
            style_cell(ws.cell(row=cur, column=j, value=sc), font=_hdr_font, fill=_hdr_fill)
        cur += 1

        # One row per room
        for room in rooms:
            style_cell(ws.cell(row=cur, column=1, value=room.room_id), fill=_room_fill)
            for j, sc in enumerate(slot_codes, start=2):
                value = room_slot_course.get((room.room_id, sc), "")
                style_cell(ws.cell(row=cur, column=j, value=value), fill=_course_fill if value else None)
            cur += 1

        cur += 2  # gap before the next building table

    wb.save(output)
    output.seek(0)
    return output
