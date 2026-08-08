from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import ExcelUploadSerializer
from .services import import_excel,run_allocation
from django.http import HttpResponse
from .services import generate_timetable_excel,generate_timetable_excel2,generate_timetable_excel3
from apps.scheduler.models import SlotSchedule, Period, Slot


class TpPtTableView(APIView):
    def get(self, request):
        DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

        periods = [
            {
                "number": p.period_number,
                "start": p.start_time.strftime("%H:%M"),
                "end": p.end_time.strftime("%H:%M"),
                "before_lunch": p.period_number <= 4,
            }
            for p in Period.objects.order_by("period_number")
        ]

        rows = []
        schedules = (
            SlotSchedule.objects
            .select_related("slot_code")
            .order_by("day_of_week", "period_number_id", "slot_code_id")
        )
        for schedule in schedules:
            rows.append({
                "slot": schedule.slot_code_id,
                "type": schedule.slot_code.slot_type,
                "day": schedule.day_of_week,
                "period": schedule.period_number_id,
                "tp_pt": schedule.tp_pt,
            })

        return Response({"days": DAYS, "periods": periods, "rows": rows})


class UploadExcelView(APIView):
    def post(self, request):
        serializer = ExcelUploadSerializer(data=request.data)
        if not serializer.is_valid():
            print(serializer.errors)
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        serializer.is_valid(raise_exception=True)
        file = serializer.validated_data["file"]
        try:
            result = import_excel(file)
            return Response( result , status=status.HTTP_201_CREATED)

        except ValueError as e:
            return Response( {"error": str(e)} , status=status.HTTP_400_BAD_REQUEST)
        


class RunAllocationView(APIView):
    def post(self, request):
        result = run_allocation()
        return Response(result)
    
class DownloadTimetableView(APIView):

    def get(self, request):

        excel_file = generate_timetable_excel()

        response = HttpResponse(
            excel_file.read(),
            content_type=(
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        )

        response[
            "Content-Disposition"
        ] = (
            'attachment; filename="timetable.xlsx"'
        )

        return response
    
class DownloadTimetableView2(APIView):

    def get(self, request):

        excel_file = generate_timetable_excel2()

        response = HttpResponse(
            excel_file.read(),
            content_type=(
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        )

        response[
            "Content-Disposition"
        ] = (
            'attachment; filename="timetable.xlsx"'
        )

        return response


class DownloadTimetableView3(APIView):
    """Combined rooms x slots workbook (LA / LA II / Lab tables)."""

    def get(self, request):
        excel_file = generate_timetable_excel3()
        response = HttpResponse(
            excel_file.read(),
            content_type=(
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            ),
        )
        response["Content-Disposition"] = 'attachment; filename="rooms_by_slot.xlsx"'
        return response


# ============================================================
#  TP/PT timetable editing (persists to SlotSchedule / Period)
# ============================================================

class ScheduleCellView(APIView):

    def post(self, request):
        slot = request.data.get("slot")
        day = request.data.get("day")
        period = request.data.get("period")

        if not (slot and day and period):
            return Response({"error": "slot, day and period are required"},
                            status=status.HTTP_400_BAD_REQUEST)
        try:
            slot_obj = Slot.objects.get(slot_code=slot)
        except Slot.DoesNotExist:
            return Response({"error": f"unknown slot '{slot}'"},
                            status=status.HTTP_400_BAD_REQUEST)
        try:
            period_obj = Period.objects.get(period_number=period)
        except Period.DoesNotExist:
            return Response({"error": f"unknown period '{period}'"},
                            status=status.HTTP_400_BAD_REQUEST)

        tp_pt = request.data.get("tp_pt") or None
        if tp_pt not in (None, "TP", "PT"):
            return Response({"error": "tp_pt must be 'TP' or 'PT'"},
                            status=status.HTTP_400_BAD_REQUEST)

        row, created = SlotSchedule.objects.get_or_create(
            slot_code=slot_obj, day_of_week=day, period_number=period_obj,
            defaults={"tp_pt": tp_pt},
        )
        # Existing cell re-added under a different sequence -> move it.
        if not created and tp_pt and row.tp_pt != tp_pt:
            row.tp_pt = tp_pt
            row.save()
        return Response(
            {"slot": slot, "day": day, "period": int(period), "tp_pt": row.tp_pt},
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )

    def delete(self, request):
        slot = request.data.get("slot")
        day = request.data.get("day")
        period = request.data.get("period")
        SlotSchedule.objects.filter(
            slot_code_id=slot, day_of_week=day, period_number_id=period,
        ).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PeriodView(APIView):


    def post(self, request):
        start = request.data.get("start")
        end = request.data.get("end")
        if not (start and end):
            return Response({"error": "start and end are required"},
                            status=status.HTTP_400_BAD_REQUEST)

        last = Period.objects.order_by("-period_number").first()
        number = (last.period_number + 1) if last else 1
        Period.objects.create(period_number=number, start_time=start, end_time=end)
        return Response(
            {"number": number, "start": start, "end": end, "before_lunch": number <= 4},
            status=status.HTTP_201_CREATED,
        )

    def patch(self, request):
        number = request.data.get("number")
        try:
            period = Period.objects.get(period_number=number)
        except Period.DoesNotExist:
            return Response({"error": f"unknown period '{number}'"},
                            status=status.HTTP_400_BAD_REQUEST)
        if request.data.get("start"):
            period.start_time = request.data["start"]
        if request.data.get("end"):
            period.end_time = request.data["end"]
        period.save()
        period.refresh_from_db()  # turn the saved strings back into time objects
        return Response({
            "number": period.period_number,
            "start": period.start_time.strftime("%H:%M"),
            "end": period.end_time.strftime("%H:%M"),
        })

    def delete(self, request):
        number = request.data.get("number")
        Period.objects.filter(period_number=number).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)