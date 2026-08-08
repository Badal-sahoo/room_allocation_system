from django.urls import path
from .views import (
    UploadExcelView,RunAllocationView,DownloadTimetableView,DownloadTimetableView2,DownloadTimetableView3,
    TpPtTableView,ScheduleCellView,PeriodView,
)

urlpatterns = [
    path( "upload-excel/", UploadExcelView.as_view(), name="upload-excel"),
    path("run-allocation/",RunAllocationView.as_view()),
    path("download-timetable/",DownloadTimetableView.as_view(),name="download-timetable"),
    path("download-timetable2/",DownloadTimetableView2.as_view(),name="download-timetable2"),
    path("download-timetable3/",DownloadTimetableView3.as_view(),name="download-timetable3"),
    path("tp-pt/",TpPtTableView.as_view(),name="tp-pt"),
    path("schedule/cell/",ScheduleCellView.as_view(),name="schedule-cell"),
    path("schedule/period/",PeriodView.as_view(),name="schedule-period"),
]