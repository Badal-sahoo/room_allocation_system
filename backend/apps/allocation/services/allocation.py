"""Room allocation: assign rooms to allocation requests."""
from bisect import bisect_left

from django.db import transaction

from apps.scheduler.models import SlotSchedule
from apps.infrastructure.models import Room
from apps.allocation.models import AllocationRequest, Allocation, TheoryRoomLabCourse


def is_first_year(course_code):
    return len(course_code) >= 3 and course_code[2] == "1"


def _unallocated_entry(request, eligible_rooms, slot_times):
    """Build the response entry for a request that could not be placed, with a
    human-readable reason. Because occupancy only ever grows during a run, if a
    request is left over then no eligible room that fits was free at its time —
    so the reason is one of: unscheduled slot, no room big enough, or a clash.
    """
    times = slot_times.get(request.slot_id)
    if not times:
        reason = "This slot has no scheduled periods, so it cannot be placed."
    elif not any(room.max_capacity >= request.strength for room in eligible_rooms):
        largest = max((room.max_capacity for room in eligible_rooms), default=0)
        reason = (
            f"No room is large enough: needs {request.strength} seats, "
            f"but the largest eligible room holds {largest}."
        )
    else:
        reason = "All rooms big enough are already booked during this slot's time(s)."

    return {
        "course": request.course_code,
        "section": request.section,
        "slot": request.slot.slot_code,
        "strength": request.strength,
        "reason": reason,
    }


def room_allocation(rooms, requests, occupancy, slot_times):
    capacities = [room.max_capacity for room in rooms]

    placed = []
    not_placed = []
    for request in requests:
        needed_times = slot_times.get(request.slot_id)
        if not needed_times:
            not_placed.append(request)
            continue

        start = bisect_left(capacities, request.strength)

        chosen_room = None
        for i in range(start, len(rooms)):
            room = rooms[i]
            busy_times = occupancy[room.room_id]
            is_free = True
            for time in needed_times:
                if time in busy_times:
                    is_free = False
                    break

            if is_free:
                chosen_room = room
                break

        if chosen_room is None:
            not_placed.append(request)
        else:
            placed.append(Allocation(request=request, room=chosen_room))
            for time in needed_times:
                occupancy[chosen_room.room_id].add(time)

    return placed, not_placed


@transaction.atomic
def run_allocation():
    Allocation.objects.all().delete()

    slot_times = {}
    for schedule in SlotSchedule.objects.all():
        slot_code = schedule.slot_code_id
        time = (schedule.day_of_week, schedule.period_number_id)
        if slot_code not in slot_times:
            slot_times[slot_code] = set()
        slot_times[slot_code].add(time)


    special_courses = []
    for course in TheoryRoomLabCourse.objects.all():
        special_courses.append(course.course_code)

    # Cells that have a theory slot (opposite sequence). A special practical qualifies
    # as a theory-room lab only if it shares a cell with a theory slot; one that has no
    # theory pair (e.g. PY) has no theory column to sit under, so it is a normal lab.
    theory_cells = set(
        SlotSchedule.objects.filter(slot_code__slot_type="Theory")
        .values_list("day_of_week", "period_number_id")
    )

    # room_id is a stable tiebreak so allocation is deterministic across runs
    la_rooms   = list(Room.objects.filter(building="LA").order_by("max_capacity", "room_id"))
    laII_rooms = list(Room.objects.filter(building="LAII").order_by("max_capacity", "room_id"))
    lab_rooms  = list(Room.objects.filter(building="LAB").order_by("max_capacity", "room_id"))
    print(la_rooms)
    occupancy = {}
    for room in Room.objects.all():
        occupancy[room.room_id] = set()

    # strength drives the priority (ascending) so smaller requests are placed first and
    # claim the tightest-fitting free room, rather than being left with only oversized
    # rooms after larger requests have already taken the small/medium ones;
    # course_code/section are stable tiebreaks so equal-strength requests don't reorder
    # run-to-run (which room they land in).
    requests = list(
        AllocationRequest.objects.select_related("slot").order_by("strength", "course_code", "section")
    )

    first_year_theory = []
    other_year_theory = []
    special_labs = []
    normal_labs = []

    for request in requests:
        slot_type = request.slot.slot_type

        if slot_type == "Theory":
            if is_first_year(request.course_code):
                first_year_theory.append(request)
            else:
                other_year_theory.append(request)
        else:
            has_theory_pair = bool(slot_times.get(request.slot_id, set()) & theory_cells)
            if request.course_code in special_courses and has_theory_pair:
                special_labs.append(request)
            else:
                normal_labs.append(request)

    allocated = []
    theory_unallocated = []   # left over after the lecture-hall (LA / LAII) passes
    lab_unallocated = []      # left over after the lab pass

    placed, left = room_allocation(laII_rooms, first_year_theory, occupancy, slot_times)
    allocated += placed
    theory_unallocated += left

    placed, left = room_allocation(la_rooms, other_year_theory, occupancy, slot_times)
    allocated += placed
    placed, left = room_allocation(laII_rooms, left, occupancy, slot_times)
    allocated += placed
    theory_unallocated += left

    first_year_special = []
    other_year_special = []
    for request in special_labs:
        if is_first_year(request.course_code):
            first_year_special.append(request)
        else:
            other_year_special.append(request)


    # Special "theory-room" labs must land in a lecture hall that is free at the
    # practical's own (day, period) cells -- the same freeness check as any other
    # class, just targeting lecture halls. Give priority to LA, overflow to LA II
    # when no LA room is left, and only then fall back to a lab room. (Checking the
    # full weekly theory span here would wrongly reject halls that are free at the
    # practical's cells but busy at other cells of those theory slots.)
    placed, left = room_allocation(la_rooms, other_year_special, occupancy, slot_times)
    allocated += placed
    placed, fallback_other = room_allocation(laII_rooms, left, occupancy, slot_times)
    allocated += placed

    placed, left = room_allocation(laII_rooms, first_year_special, occupancy, slot_times)
    allocated += placed
    placed, fallback_first = room_allocation(la_rooms, left, occupancy, slot_times)
    allocated += placed

    lab_requests = normal_labs + fallback_first + fallback_other
    lab_requests.sort(key=lambda request: request.strength)

    placed, left = room_allocation(lab_rooms, lab_requests, occupancy, slot_times)
    allocated += placed
    lab_unallocated += left

    Allocation.objects.bulk_create(allocated)

    # Explain each leftover against the rooms it was actually eligible for:
    # first-year theory could only use LAII; other-year theory could use LA + LAII
    # (overflow); labs (incl. special-lab fallbacks) could only use the lab rooms.
    unallocated_info = []
    for request in theory_unallocated:
        eligible = laII_rooms if is_first_year(request.course_code) else la_rooms + laII_rooms
        unallocated_info.append(_unallocated_entry(request, eligible, slot_times))
    for request in lab_unallocated:
        unallocated_info.append(_unallocated_entry(request, lab_rooms, slot_times))

    return {
        "allocated": len(allocated),
        "unallocated": unallocated_info,
    }
