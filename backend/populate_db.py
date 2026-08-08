"""
Populate the scheduler and infrastructure tables with real exported data.

Run from the backend/ directory (where manage.py lives):

    python populate_db.py

or:

    python manage.py shell < populate_db.py

Safe to run multiple times - it uses get_or_create so it wont create duplicates.
"""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.db import transaction

from apps.infrastructure.models import Room
from apps.scheduler.models import Period, Slot, SlotSchedule, SlotAssociation


@transaction.atomic
def run():
    # ------------------------------------------------------------------ Periods
    periods = [
        (1, '08:00:00', '08:55:00'),
        (2, '09:00:00', '09:55:00'),
        (3, '10:00:00', '10:55:00'),
        (4, '11:05:00', '12:00:00'),
        (5, '13:15:00', '14:10:00'),
        (6, '14:15:00', '15:10:00'),
        (7, '15:15:00', '16:10:00'),
        (8, '16:20:00', '17:15:00'),
        (9, '17:20:00', '18:15:00'),
    ]
    for num, start, end in periods:
        Period.objects.get_or_create(
            period_number=num,
            defaults={"start_time": start, "end_time": end},
        )

    # -------------------------------------------------------------------- Slots
    slots = [
        ('A', 'Theory'),
        ('B', 'Theory'),
        ('C', 'Theory'),
        ('D', 'Theory'),
        ('P1', 'Practical_3Hr'),
        ('P2', 'Practical_2Hr'),
        ('PA', 'Practical_3Hr'),
        ('PB', 'Practical_3Hr'),
        ('PC', 'Practical_3Hr'),
        ('PD', 'Practical_3Hr'),
        ('PE', 'Practical_3Hr'),
        ('PF', 'Practical_3Hr'),
        ('PG', 'Practical_3Hr'),
        ('PH', 'Practical_3Hr'),
        ('PI', 'Practical_2Hr'),
        ('PJ', 'Practical_2Hr'),
        ('PK', 'Practical_2Hr'),
        ('PL', 'Practical_2Hr'),
        ('PM', 'Practical_2Hr'),
        ('PN', 'Practical_2Hr'),
        ('PQ', 'Practical_2Hr'),
        ('PS', 'Practical_2Hr'),
        ('PU', 'Practical_2Hr'),
        ('PV', 'Practical_2Hr'),
        ('PW', 'Practical_2Hr'),
        ('PX', 'Practical_3Hr'),
        ('PY', 'Practical_3Hr'),
        ('PZ', 'Practical_2Hr'),
        ('SA1', 'Tutorial'),
        ('SB1', 'Tutorial'),
        ('SC1', 'Tutorial'),
        ('SJ1', 'Tutorial'),
        ('SK1', 'Tutorial'),
        ('SL1', 'Tutorial'),
        ('SM1', 'Tutorial'),
        ('T1', 'Tutorial'),
        ('T2', 'Tutorial'),
        ('TA', 'Theory'),
        ('TB', 'Theory'),
        ('TC', 'Theory'),
        ('TD', 'Theory'),
        ('TE', 'Theory'),
        ('TF', 'Theory'),
        ('TG', 'Theory'),
        ('TG1', 'Tutorial'),
        ('TG2', 'Tutorial'),
        ('TG3', 'Tutorial'),
        ('TJ', 'Theory'),
        ('TK', 'Theory'),
        ('TL', 'Theory'),
        ('TM', 'Theory'),
        ('ZA', 'Theory'),
        ('ZB', 'Theory'),
    ]
    for code, stype in slots:
        Slot.objects.get_or_create(slot_code=code, defaults={"slot_type": stype})

    # ------------------------------------------------------------ SlotSchedules
    # (slot_code, day_of_week, period_number, tp_pt)
    schedules = [
        ('A', 'Monday', 1, 'TP'),
        ('A', 'Wednesday', 3, 'TP'),
        ('B', 'Thursday', 4, 'PT'),
        ('B', 'Tuesday', 2, 'PT'),
        ('C', 'Monday', 5, 'TP'),
        ('D', 'Friday', 6, 'PT'),
        ('P1', 'Wednesday', 5, 'TP'),
        ('P2', 'Thursday', 7, 'PT'),
        ('PA', 'Monday', 5, 'TP'),
        ('PA', 'Monday', 6, 'TP'),
        ('PA', 'Monday', 7, 'TP'),
        ('PB', 'Tuesday', 5, 'TP'),
        ('PB', 'Tuesday', 6, 'TP'),
        ('PB', 'Tuesday', 7, 'TP'),
        ('PC', 'Thursday', 5, 'TP'),
        ('PC', 'Thursday', 6, 'TP'),
        ('PC', 'Thursday', 7, 'TP'),
        ('PD', 'Friday', 5, 'TP'),
        ('PD', 'Friday', 6, 'TP'),
        ('PD', 'Friday', 7, 'TP'),
        ('PE', 'Monday', 1, 'PT'),
        ('PE', 'Monday', 2, 'PT'),
        ('PE', 'Monday', 3, 'PT'),
        ('PF', 'Tuesday', 1, 'PT'),
        ('PF', 'Tuesday', 2, 'PT'),
        ('PF', 'Tuesday', 3, 'PT'),
        ('PG', 'Thursday', 1, 'PT'),
        ('PG', 'Thursday', 2, 'PT'),
        ('PG', 'Thursday', 3, 'PT'),
        ('PH', 'Friday', 1, 'PT'),
        ('PH', 'Friday', 2, 'PT'),
        ('PH', 'Friday', 3, 'PT'),
        ('PI', 'Monday', 5, 'TP'),
        ('PI', 'Monday', 6, 'TP'),
        ('PJ', 'Tuesday', 5, 'TP'),
        ('PJ', 'Tuesday', 6, 'TP'),
        ('PK', 'Thursday', 5, 'TP'),
        ('PK', 'Thursday', 6, 'TP'),
        ('PL', 'Friday', 5, 'TP'),
        ('PL', 'Friday', 6, 'TP'),
        ('PM', 'Monday', 1, 'PT'),
        ('PM', 'Monday', 2, 'PT'),
        ('PN', 'Tuesday', 1, 'PT'),
        ('PN', 'Tuesday', 2, 'PT'),
        ('PQ', 'Thursday', 1, 'PT'),
        ('PQ', 'Thursday', 2, 'PT'),
        ('PS', 'Friday', 1, 'PT'),
        ('PS', 'Friday', 2, 'PT'),
        ('PU', 'Wednesday', 3, 'PT'),
        ('PU', 'Wednesday', 4, 'PT'),
        ('PV', 'Wednesday', 6, 'TP'),
        ('PV', 'Wednesday', 7, 'TP'),
        ('PW', 'Wednesday', 8, 'TP'),
        ('PW', 'Wednesday', 9, 'TP'),
        ('PX', 'Wednesday', 2, 'PT'),
        ('PX', 'Wednesday', 3, 'PT'),
        ('PX', 'Wednesday', 4, 'PT'),
        ('PY', 'Wednesday', 6, 'TP'),
        ('PY', 'Wednesday', 7, 'TP'),
        ('PY', 'Wednesday', 8, 'TP'),
        ('PZ', 'Wednesday', 1, 'PT'),
        ('PZ', 'Wednesday', 2, 'PT'),
        ('SA1', 'Wednesday', 6, 'PT'),
        ('SB1', 'Wednesday', 7, 'PT'),
        ('SC1', 'Wednesday', 8, 'PT'),
        ('SJ1', 'Wednesday', 2, 'TP'),
        ('SK1', 'Wednesday', 3, 'TP'),
        ('SL1', 'Wednesday', 4, 'TP'),
        ('SM1', 'Wednesday', 1, 'TP'),
        ('T1', 'Friday', 8, None),
        ('T2', 'Monday', 9, None),
        ('TA', 'Friday', 2, 'TP'),
        ('TA', 'Monday', 1, 'TP'),
        ('TA', 'Thursday', 3, 'TP'),
        ('TB', 'Friday', 3, 'TP'),
        ('TB', 'Monday', 2, 'TP'),
        ('TB', 'Tuesday', 1, 'TP'),
        ('TC', 'Monday', 3, 'TP'),
        ('TC', 'Thursday', 1, 'TP'),
        ('TC', 'Tuesday', 2, 'TP'),
        ('TD', 'Friday', 1, 'TP'),
        ('TD', 'Thursday', 2, 'TP'),
        ('TD', 'Tuesday', 3, 'TP'),
        ('TE', 'Friday', 4, 'TP'),
        ('TE', 'Monday', 4, 'TP'),
        ('TE', 'Tuesday', 4, 'TP'),
        ('TF', 'Monday', 8, 'PT'),
        ('TF', 'Thursday', 8, 'PT'),
        ('TF', 'Tuesday', 8, 'PT'),
        ('TG', 'Friday', 8, 'PT'),
        ('TG', 'Thursday', 4, 'TP'),
        ('TG', 'Wednesday', 5, 'PT'),
        ('TJ', 'Friday', 6, 'PT'),
        ('TJ', 'Monday', 5, 'PT'),
        ('TJ', 'Thursday', 7, 'PT'),
        ('TK', 'Friday', 7, 'PT'),
        ('TK', 'Monday', 6, 'PT'),
        ('TK', 'Tuesday', 5, 'PT'),
        ('TL', 'Monday', 7, 'PT'),
        ('TL', 'Thursday', 5, 'PT'),
        ('TL', 'Tuesday', 6, 'PT'),
        ('TM', 'Friday', 5, 'PT'),
        ('TM', 'Thursday', 6, 'PT'),
        ('TM', 'Tuesday', 7, 'PT'),
        ('ZA', 'Friday', 9, 'PT'),
        ('ZA', 'Monday', 9, 'PT'),
        ('ZA', 'Wednesday', 9, 'PT'),
        ('ZB', 'Thursday', 9, 'PT'),
        ('ZB', 'Tuesday', 9, 'PT'),
    ]
    for code, day, period, tp_pt in schedules:
        SlotSchedule.objects.get_or_create(
            slot_code_id=code,
            day_of_week=day,
            period_number_id=period,
            defaults={"tp_pt": tp_pt},
        )

    # ------------------------------------------------------- SlotAssociations
    associations = [
        ('A', 'T1'),
        ('B', 'T2'),
        ('TA', 'SA1'),
        ('TB', 'SB1'),
        ('TC', 'SC1'),
        ('TD', 'TG1'),
        ('TE', 'TG2'),
        ('TF', 'TG3'),
        ('TJ', 'SJ1'),
        ('TK', 'SK1'),
        ('TL', 'SL1'),
        ('TM', 'SM1'),
    ]
    for theory, tutorial in associations:
        SlotAssociation.objects.get_or_create(
            theory_slot_code_id=theory,
            tutorial_slot_code_id=tutorial,
        )

    # -------------------------------------------------------------------- Rooms
    rooms = [
        ('LA-101', 'Lecture Hall', 'LA', 120),
        ('LA-102', 'Lecture Hall', 'LA', 90),
        ('LA004', 'Lecture Hall', 'LA', 168),
        ('LA008', 'Lecture Hall', 'LA', 72),
        ('LA009', 'Lecture Hall', 'LA', 198),
        ('LA010', 'Lecture Hall', 'LA', 72),
        ('LA014', 'Lecture Hall', 'LA', 168),
        ('LA101', 'Lecture Hall', 'LA', 126),
        ('LA104', 'Lecture Hall', 'LA', 168),
        ('LA108', 'Lab', 'LAB', 60),
        ('LA109', 'Lab', 'LAB', 130),
        ('LA110', 'Lab', 'LAB', 50),
        ('LA114', 'Lecture Hall', 'LA', 168),
        ('LA116', 'Lecture Hall', 'LA', 56),
        ('LA117', 'Lecture Hall', 'LA', 126),
        ('LA201', 'Lecture Hall', 'LA', 126),
        ('LA204', 'Lecture Hall', 'LA', 288),
        ('LA208', 'Lab', 'LAB', 40),
        ('LA209', 'Lab', 'LAB', 120),
        ('LA214', 'Lecture Hall', 'LA', 288),
        ('LA216', 'Lecture Hall', 'LA', 64),
        ('LA217', 'Lecture Hall', 'LA', 126),
        ('LA301', 'Lecture Hall', 'LA', 84),
        ('LA302', 'Lecture Hall', 'LA', 50),
        ('LA309', 'Lab', 'LAB', 120),
        ('LA316', 'Lecture Hall', 'LA', 56),
        ('LA317', 'Lecture Hall', 'LA', 84),
        ('LA322', 'Lecture Hall', 'LA', 30),
        ('LA401', 'Lecture Hall', 'LA', 84),
        ('LA402', 'Lecture Hall', 'LA', 50),
        ('LA409', 'Lab', 'LAB', 120),
        ('LA416', 'Lecture Hall', 'LA', 48),
        ('LA417', 'Lecture Hall', 'LA', 84),
        ('LA418', 'Lecture Hall', 'LA', 30),
        ('LA420', 'Lecture Hall', 'LA', 30),
        ('LAB-1', 'Lab', 'LAB', 40),
        ('LAB-2', 'Lab', 'LAB', 30),
        ('LAII-201', 'Lecture Hall', 'LAII', 150),
        ('LAII-202', 'Lecture Hall', 'LAII', 60),
        ('LAII001', 'Lecture Hall', 'LAII', 96),
        ('LAII002', 'Lecture Hall', 'LAII', 144),
        ('LAII006', 'Lecture Hall', 'LAII', 120),
        ('LAII009', 'Lecture Hall', 'LAII', 144),
        ('LAII012', 'Lecture Hall', 'LAII', 96),
        ('LAII101', 'Lecture Hall', 'LAII', 96),
        ('LAII104', 'Lecture Hall', 'LAII', 144),
        ('LAII109', 'Lecture Hall', 'LAII', 64),
        ('LAII114', 'Lecture Hall', 'LAII', 64),
        ('LAII118', 'Lecture Hall', 'LAII', 144),
        ('LAII122', 'Lecture Hall', 'LAII', 96),
        ('LAII201', 'Lecture Hall', 'LAII', 96),
        ('LAII204', 'Lecture Hall', 'LAII', 200),
        ('LAII218', 'Lecture Hall', 'LAII', 200),
        ('LAII222', 'Lecture Hall', 'LAII', 96),
        ('LAII301', 'Lecture Hall', 'LAII', 60),
        ('LAII309', 'Lecture Hall', 'LAII', 48),
        ('LAII314', 'Lecture Hall', 'LAII', 48),
        ('LAII321', 'Lecture Hall', 'LAII', 48),
        ('LAII322', 'Lecture Hall', 'LAII', 60),
    ]
    for room_id, rtype, building, cap in rooms:
        Room.objects.get_or_create(
            room_id=room_id,
            defaults={"room_type": rtype, "building": building, "max_capacity": cap},
        )

    # ---------------------------------------------------------------- Summary
    print("Populated:")
    print(f"  Periods:          {Period.objects.count()}")
    print(f"  Slots:            {Slot.objects.count()}")
    print(f"  SlotSchedules:    {SlotSchedule.objects.count()}")
    print(f"  SlotAssociations: {SlotAssociation.objects.count()}")
    print(f"  Rooms:            {Room.objects.count()}")


if __name__ == "__main__":
    run()
else:
    run()
