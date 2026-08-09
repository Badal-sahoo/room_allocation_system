from django.db import models

# Create your models here.
class Period(models.Model):
    period_number = models.PositiveIntegerField(primary_key=True)
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        ordering = ['period_number']

    def __str__(self):
        return f"Period {self.period_number} ({self.start_time} - {self.end_time})"
    
class Slot(models.Model):
    class SlotType(models.TextChoices):
        THEORY = 'Theory', 'Theory'
        PRACTICAL_3HR = 'Practical_3Hr', 'Practical 3Hr'
        PRACTICAL_2HR = 'Practical_2Hr', 'Practical 2Hr'
        TUTORIAL = 'Tutorial', 'Tutorial'

    slot_code = models.CharField(max_length=10, primary_key=True)
    slot_type = models.CharField(max_length=20, choices=SlotType.choices)

    def __str__(self):
        return f"{self.slot_code} ({self.slot_type})"


class SlotSchedule(models.Model):
    class DayOfWeek(models.TextChoices):
        MONDAY = 'Monday', 'Monday'
        TUESDAY = 'Tuesday', 'Tuesday'
        WEDNESDAY = 'Wednesday', 'Wednesday'
        THURSDAY = 'Thursday', 'Thursday'
        FRIDAY = 'Friday', 'Friday'

    class Sequence(models.TextChoices):
        TP = 'TP', 'Theory then Practical'
        PT = 'PT', 'Practical then Theory'

    slot_code = models.ForeignKey(Slot, on_delete=models.CASCADE, related_name="schedules")
    day_of_week = models.CharField(max_length=10, choices=DayOfWeek.choices)
    period_number = models.ForeignKey(Period, on_delete=models.CASCADE)
    tp_pt = models.CharField(max_length=2, choices=Sequence.choices, null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['slot_code', 'day_of_week', 'period_number'],
                name='unique_slot_day_period'
            )
        ]

    def __str__(self):
        return f"{self.slot_code.slot_code} - {self.day_of_week} - {self.period_number.period_number}"

class SlotAssociation(models.Model):
    theory_slot_code = models.ForeignKey(Slot, on_delete=models.CASCADE, related_name='theory_associations')
    tutorial_slot_code = models.ForeignKey(Slot, on_delete=models.CASCADE, related_name='tutorial_associations')

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['theory_slot_code', 'tutorial_slot_code'],
                name='unique_theory_tutorial_pair'
            )
        ]

    def __str__(self):
        return f"{self.theory_slot_code.slot_code} -> {self.tutorial_slot_code.slot_code}"