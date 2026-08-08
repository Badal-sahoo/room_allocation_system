from django.db import models

# Create your models here.
class Room(models.Model):
    class RoomType(models.TextChoices):
        LECTURE_HALL = 'Lecture Hall', 'Lecture Hall'
        LAB = 'Lab', 'Lab'

    class Building(models.TextChoices):
        LA = 'LA', 'LA'          
        LAII = 'LAII', 'LA II'   
        LAB = 'LAB', 'Lab'       

    room_id = models.CharField(primary_key=True,max_length=20)
    room_type = models.CharField(max_length=20, choices=RoomType.choices)
    building = models.CharField(max_length=4, choices=Building.choices, default=Building.LA)
    max_capacity = models.IntegerField()

    def __str__(self):
        return f'{self.room_id}'