"""Downloads: build the timetable / allocation Excel exports from allocations.

Three exports, each a rooms x slots matrix filled from one joined query:
  1. generate_timetable_excel  - day-wise, halls under theory slots + labs under practicals
  2. generate_timetable_excel2 - flat allocation report, one row per allocation
  3. generate_timetable_excel3 - whole week, no day axis
"""
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import PatternFill, Border, Side
from openpyxl.utils import get_column_letter

from apps.scheduler.models import Slot, SlotSchedule
from apps.infrastructure.models import Room
from apps.allocation.models import Allocation

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

COLUMN_WIDTH = 18
def set_width(ws, width=COLUMN_WIDTH):
    for i in range(1, ws.max_column + 1):
        ws.column_dimensions[get_column_letter(i)].width = width


ORANGE = PatternFill("solid", start_color="ED7D31")   # heading rows
GREEN = PatternFill("solid", start_color="A9D18E")    # first 2 columns
BLUE = PatternFill("solid", start_color="9DC3E6")     # everything else
GREEN_COLS = 2
_thin = Side(style="thin")
BORDER = Border(left=_thin, right=_thin, top=_thin, bottom=_thin)
def write(ws, values, heading=False):
    ws.append(values)
    for i in range(1, len(values) + 1):
        cell = ws.cell(row=ws.max_row, column=i)
        cell.fill = ORANGE if heading else GREEN if i <= GREEN_COLS else BLUE
        cell.border = BORDER




#----------------------------------------------------------------------------------------------------------------------------------------------------------------
# 1. DAY-WISE TIMETABLE

PRACTICAL_TYPES = ["Practical_2Hr", "Practical_3Hr"]
def generate_timetable_excel():
    output = BytesIO()
    wb = Workbook()
    ws = wb.active
    ws.title = "Timetable"

    #fetch all rooms and indexed them
    rooms = list(Room.objects.all().order_by("room_id"))
    theory_rooms = [room for room in rooms if room.room_type == "Lecture Hall"]
    lab_rooms = [room for room in rooms if room.room_type == "Lab"]
    theory_room_index = {room.room_id: i for i, room in enumerate(theory_rooms)}
    lab_room_index = {room.room_id: i for i, room in enumerate(lab_rooms)}

    #fetch all slots according to day and their type and indexed them
    all_schedules = list(
        SlotSchedule.objects
        .filter(day_of_week__in=DAYS)
        .select_related("slot_code")
        .order_by("day_of_week", "period_number__period_number")
    )
    theory_slots_by_day = {day: [] for day in DAYS}
    practical_slots_by_day = {day: [] for day in DAYS}

    theory_at_cell = {}

    for schedule in all_schedules:
        day = schedule.day_of_week
        slot_code = schedule.slot_code.slot_code
        slot_type = schedule.slot_code.slot_type

        if slot_type == "Theory":
            theory_at_cell[(day, schedule.period_number_id)] = slot_code
            if slot_code not in theory_slots_by_day[day]:
                theory_slots_by_day[day].append(slot_code)

        elif slot_type in PRACTICAL_TYPES:
            if slot_code not in practical_slots_by_day[day]:
                practical_slots_by_day[day].append(slot_code)

    theory_slot_index = {
        day: {sc: i for i, sc in enumerate(theory_slots_by_day[day])}
        for day in DAYS
    }
    practical_slot_index = {
        day: {sc: i for i, sc in enumerate(practical_slots_by_day[day])}
        for day in DAYS
    }


    #created a 2D matrix for room x slot for a particular day
    theory_timetable = {
        day: [[""] * len(theory_slots_by_day[day]) for _ in theory_rooms]
        for day in DAYS
    }
    lab_timetable = {
        day: [[""] * len(practical_slots_by_day[day]) for _ in lab_rooms]
        for day in DAYS
    }

    # ALL ALLOCATIONS — ONE JOINED QUERY
    rows = list(
        Allocation.objects
        .filter(request__slot__schedules__day_of_week__in=DAYS)
        .values(
            "request__course_code",
            "request__section",
            "room__room_id",
            "request__slot__slot_code",
            "request__slot__slot_type",
            "request__slot__schedules__day_of_week",
            "request__slot__schedules__period_number",
        )
    )

    #  PUT EACH ALLOCATION INTO THE CORRECT MATRIX
    for row in rows:
        day = row["request__slot__schedules__day_of_week"]
        period = row["request__slot__schedules__period_number"]
        room_id = row["room__room_id"]
        slot_code = row["request__slot__slot_code"]
        slot_type = row["request__slot__slot_type"]

        value = f"{row['request__course_code']} | {row['request__section']}"

        # SPECIAL: a practical sitting in a lecture hall can only be a
        if slot_type in PRACTICAL_TYPES and room_id in theory_room_index:
            column_slot = theory_at_cell.get((day, period))
            col = theory_slot_index[day].get(column_slot)
            if col is not None:
                theory_timetable[day][theory_room_index[room_id]][col] = value

        # THEORY
        elif slot_type == "Theory":
            room_i = theory_room_index.get(room_id)
            col = theory_slot_index[day].get(slot_code)
            if room_i is not None and col is not None:
                theory_timetable[day][room_i][col] = value

        # PRACTICAL
        elif slot_type in PRACTICAL_TYPES:
            room_i = lab_room_index.get(room_id)
            col = practical_slot_index[day].get(slot_code)
            if room_i is not None and col is not None:
                lab_timetable[day][room_i][col] = value



    # WRITE THE MATRICES TO EXCEL
    for day in DAYS:
        write(ws, [day.upper()], heading=True)

        tables = [
            ("Rooms", theory_rooms, theory_slots_by_day[day], theory_timetable[day]),
            ("Labs", lab_rooms, practical_slots_by_day[day], lab_timetable[day]),
        ]

        for title, table_rooms, slots, matrix in tables:
            if not slots:
                continue

            write(ws, [title, "Capacity", *slots], heading=True)

            # a matrix row is already the finished cell list for that room
            for room, matrix_row in zip(table_rooms, matrix):
                write(ws, [room.room_id, room.max_capacity, *matrix_row])

        ws.append([])

    set_width(ws)
    wb.save(output)
    output.seek(0)
    return output





#----------------------------------------------------------------------------------------------------------------------------------------------------------------
# 2. ALLOCATION REPORT

def generate_timetable_excel2():
    output = BytesIO()
    wb = Workbook()
    ws = wb.active
    ws.title = "Allocation Report"

    write(ws, ["Course Code","Course Name","Section","Strength","Slot","Room","Capacity",], heading=True)

    allocations = (
        Allocation.objects
        .select_related("request__slot", "room")
        .order_by("request__slot__slot_code", "room__room_id", "request__course_code", "request__section")
    )

    for allocation in allocations:
        request = allocation.request
        room = allocation.room
        write(ws, [request.course_code,request.course_name,request.section,request.strength,request.slot.slot_code,room.room_id,room.max_capacity,])

    set_width(ws)
    wb.save(output)
    output.seek(0)
    return output




#----------------------------------------------------------------------------------------------------------------------------------------------------------------
# 3. ROOMS x SLOTS (WHOLE WEEK)

def _cell(matrix, room_index, slot_index, room_id, slot_code):
    room_i = room_index.get(room_id)
    col = slot_index.get(slot_code)
    if room_i is None or col is None:
        return None
    return matrix[room_i][col]


def generate_timetable_excel3():
    output = BytesIO()
    wb = Workbook()
    ws = wb.active
    ws.title = "Rooms x Slots"

    #fetch all rooms and indexed them
    rooms = list(Room.objects.all().order_by("room_id"))
    theory_rooms = [room for room in rooms if room.room_type == "Lecture Hall"]
    lab_rooms = [room for room in rooms if room.room_type == "Lab"]
    theory_room_index = {room.room_id: i for i, room in enumerate(theory_rooms)}
    lab_room_index = {room.room_id: i for i, room in enumerate(lab_rooms)}

    #fetch all slots and indexed them: halls get theory columns, labs practical
    theory_slots = []
    practical_slots = []

    for slot in Slot.objects.all().order_by("slot_code"):
        if slot.slot_type == "Theory":
            theory_slots.append(slot.slot_code)
        elif slot.slot_type in PRACTICAL_TYPES:
            practical_slots.append(slot.slot_code)

    theory_slot_index = {sc: i for i, sc in enumerate(theory_slots)}
    practical_slot_index = {sc: i for i, sc in enumerate(practical_slots)}

    #theory slot occupying each cell, to redirect a special practical
    theory_at_cell = {
        (schedule.day_of_week, schedule.period_number_id): schedule.slot_code_id
        for schedule in SlotSchedule.objects.filter(slot_code__slot_type="Theory")
    }

    #created a 2D matrix for room x slot, cells hold a LIST because with no day
    #axis one hall can serve two special labs mapping to the same theory column
    theory_timetable = [[[] for _ in theory_slots] for _ in theory_rooms]
    lab_timetable = [[[] for _ in practical_slots] for _ in lab_rooms]

    # ALL ALLOCATIONS — ONE JOINED QUERY
    rows = list(
        Allocation.objects
        .values(
            "request__course_code",
            "request__section",
            "room__room_id",
            "request__slot__slot_code",
            "request__slot__slot_type",
            "request__slot__schedules__day_of_week",
            "request__slot__schedules__period_number",
        )
    )

    #  PUT EACH ALLOCATION INTO THE CORRECT MATRIX
    for row in rows:
        room_id = row["room__room_id"]
        slot_code = row["request__slot__slot_code"]
        slot_type = row["request__slot__slot_type"]

        value = f"{row['request__course_code']} | {row['request__section']}"

        # SPECIAL: a practical sitting in a lecture hall moves to the theory
        # slot occupying its cell
        if slot_type in PRACTICAL_TYPES and room_id in theory_room_index:
            column_slot = theory_at_cell.get((
                row["request__slot__schedules__day_of_week"],
                row["request__slot__schedules__period_number"],
            ))
            cell = _cell(theory_timetable, theory_room_index, theory_slot_index,
                         room_id, column_slot)

        # THEORY
        elif slot_type == "Theory":
            cell = _cell(theory_timetable, theory_room_index, theory_slot_index,
                         room_id, slot_code)

        # PRACTICAL
        elif slot_type in PRACTICAL_TYPES:
            cell = _cell(lab_timetable, lab_room_index, practical_slot_index,
                         room_id, slot_code)

        else:
            cell = None

        # the join fans out one row per meeting time, so skip repeats
        if cell is not None and value not in cell:
            cell.append(value)

    # WRITE THE MATRICES TO EXCEL
    tables = [
        ("Rooms", theory_rooms, theory_slots, theory_timetable),
        ("Labs", lab_rooms, practical_slots, lab_timetable),
    ]

    for title, table_rooms, slots, matrix in tables:
        write(ws, [title, *slots], heading=True)

        for room, matrix_row in zip(table_rooms, matrix):
            write(ws, [room.room_id, *[" / ".join(sorted(cell)) for cell in matrix_row]])

        ws.append([])

    set_width(ws)
    wb.save(output)
    output.seek(0)
    return output
