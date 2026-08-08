from django.contrib import admin
from .models import AllocationRequest, Allocation, TheoryRoomLabCourse

# Register your models here.


@admin.register(TheoryRoomLabCourse)
class TheoryRoomLabCourseAdmin(admin.ModelAdmin):
    list_display = ("course_code",)
    search_fields = ("course_code",)


@admin.register(AllocationRequest)
class AllocationRequestAdmin(admin.ModelAdmin):
    list_display = ("course_code", "course_name", "section", "strength", "slot")
    search_fields = ("course_code", "course_name", "section")
    list_filter = ("slot",)


@admin.register(Allocation)
class AllocationAdmin(admin.ModelAdmin):
    list_display = ("request", "room", "allocated_at")
