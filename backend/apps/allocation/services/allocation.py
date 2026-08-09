"""Room allocation: assign rooms to allocation requests."""
from bisect import bisect_left

from django.db import transaction

from apps.scheduler.models import SlotSchedule
from apps.infrastructure.models import Room
from apps.allocation.models import AllocationRequest, Allocation, TheoryRoomLabCourse


def is_first_year(course_code):
    return len(course_code) >= 3 and course_code[2] == "1"


def _unallocated_entry(request, eligible_rooms, slot_times):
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


"""
1.rooms=["la101","la201".....] non-decreasing
2.all request->course_code,course_name,section,strength,slot
3.occupancy=
{
room konse konse time k liye busy h
"la101":(("monday",1),("tuesday",3).....),
"la200":(),
.....
}
4.slot_times = 
{
"TA":(("monday",1),("tuesday",2)),
"TB":(("monday",2),("tuesday",3))....
}
"""
def room_allocation(rooms, requests, occupancy, slot_times):
    capacities = [room.max_capacity for room in rooms]

    placed = []
    not_placed = []
    for request in requests:
        needed_times = slot_times.get(request.slot_id) # ("monday",1),("tuesday",2)..... for lets say TA
        if not needed_times:
            not_placed.append(request)
            continue

        start = bisect_left(capacities, request.strength)

        chosen_room = None
        for i in range(start, len(rooms)):
            room = rooms[i]
            busy_times = occupancy[room.room_id]
            is_free = True
            """
            yeh particular room usse time slot k saare din k liye free h ki nhi
            """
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
    """
    slot_times = 
    {
    "TA":(("monday",1),("tuesday",2)),
    "TB":(("monday",2),("tuesday",3))....
    }
    """

    special_courses = []
    for course in TheoryRoomLabCourse.objects.all():
        special_courses.append(course.course_code)


    theory_cells = set(
        SlotSchedule.objects.filter(slot_code__slot_type="Theory")
        .values_list("day_of_week", "period_number_id")
    )
    """
    theory_cells = (("monday",1),("tuesday",2)...)
    """

    la_rooms   = list(Room.objects.filter(building="LA").order_by("max_capacity", "room_id"))
    laII_rooms = list(Room.objects.filter(building="LAII").order_by("max_capacity", "room_id"))
    lab_rooms = list(Room.objects.filter(building="LAB").order_by("max_capacity", "room_id"))
    
    occupancy = {}
    for room in Room.objects.all():
        occupancy[room.room_id] = set()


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
    theory_unallocated = []   
    lab_unallocated = []      
    """
    1.rooms
    2.all request->course_code,course_name,section,strength,slot
    3.occupancy=
    {
    room konse konse time k liye busy h
    "la101":(("monday",1),("tuesday",3).....),
    "la200":(),
    .....
    }
    4.slot_times = 
    {
    "TA":(("monday",1),("tuesday",2)),
    "TB":(("monday",2),("tuesday",3))....
    }
    """
    #first year students are placed in laII
    placed, left = room_allocation(laII_rooms, first_year_theory, occupancy, slot_times)
    allocated += placed
    theory_unallocated += left #generally this will be empty


    #other year students are placed in la
    placed, left = room_allocation(la_rooms, other_year_theory, occupancy, slot_times)
    allocated += placed
    #left over other theory to laII
    placed, left = room_allocation(laII_rooms, left, occupancy, slot_times)
    allocated += placed
    theory_unallocated += left

    #time for special labs...seperated for first year and other year
    first_year_special = []
    other_year_special = []
    for request in special_labs:
        if is_first_year(request.course_code):
            first_year_special.append(request)
        else:
            other_year_special.append(request)

    #here slot time mei for special labs
    # "pa":(("monday",1),("monday",2),("monday",3)) 
    

    placed, left = room_allocation(la_rooms, other_year_special, occupancy, slot_times)
    allocated += placed

    placed, fallback_first = room_allocation(laII_rooms, first_year_special, occupancy, slot_times)
    allocated += placed

    placed, fallback_other = room_allocation(laII_rooms, left, occupancy, slot_times)
    allocated += placed


    lab_requests = normal_labs + fallback_first + fallback_other
    lab_requests.sort(key=lambda request: request.strength)

    placed, left = room_allocation(lab_rooms, lab_requests, occupancy, slot_times)
    allocated += placed
    lab_unallocated += left

    Allocation.objects.bulk_create(allocated)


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
