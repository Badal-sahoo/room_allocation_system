from django.db import models
from apps.scheduler.models import Slot
from apps.infrastructure.models import Room
# Create your models here.

class AllocationRequest(models.Model):
    course_code = models.CharField(max_length=20)
    course_name = models.CharField(max_length=100)
    section = models.CharField(max_length=20)
    strength = models.PositiveIntegerField()
    slot = models.ForeignKey(Slot,on_delete=models.CASCADE)

    uploaded_at = models.DateTimeField(auto_now_add=True)

class Allocation(models.Model):
    request = models.ForeignKey(AllocationRequest,on_delete=models.CASCADE)
    room = models.ForeignKey(Room,on_delete=models.CASCADE)
    allocated_at = models.DateTimeField(auto_now_add=True)


class TheoryRoomLabCourse(models.Model):
    course_code = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.course_code