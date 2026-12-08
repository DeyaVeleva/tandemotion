from django.db import models

from profiles.models import CoachProfile, AthleteProfile


class Training(models.Model):
    title = models.CharField(max_length=100)
    start = models.DateTimeField()
    finish = models.TimeField()
    location = models.TextField(
        blank = True,
    )
    description = models.TextField(
        blank = True,
    )
    types =models.CharField(max_length=100)
    coaches = models.ManyToManyField(
        CoachProfile,
    )
    athletes = models.ManyToManyField(
        AthleteProfile,
    )
    is_completed = models.BooleanField(default=False)
    reminder_sent = models.BooleanField(default=False)
    def __str__(self):
        return f'{self.title}'
    class Meta:
        ordering = ['-start']

class TrainingType(models.Model):
    title = models.CharField(max_length=100, unique=True)
    def __str__(self):
        return self.title

class TrainingAttendance(models.Model):
    training = models.ForeignKey(
        Training,
        on_delete=models.CASCADE,
    )
    athlete = models.ForeignKey(
        AthleteProfile,
        on_delete=models.CASCADE,
    )
    attended = models.BooleanField(default=False)
    class Meta:
        unique_together = ('training', 'athlete')
