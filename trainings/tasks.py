from celery import shared_task
from coaching.models import Message
from trainings.models import Training
from datetime import timedelta
from django.utils import timezone
from asgiref.sync import sync_to_async

@shared_task
def send_training_reminder(training_id):
    training = Training.objects.get(pk=training_id)
    if training.reminder_sent:
        return
    coach = training.coaches.first()
    if not coach:
        return
    if not training.athletes.exists():
        return
    message = Message.objects.create(
        coach=coach,
        title='Training Reminder',
        message=f"Training {training.title} begins in 24 hours",
    )
    message.athletes.add(*training.athletes.all())
    training.reminder_sent = True
    training.save(update_fields=['reminder_sent'])

@shared_task
def schedule_training_reminders():
    now = timezone.now()
    start_window = now+timedelta(hours=23)
    end_window = now+timedelta(hours=24)
    trainings = Training.objects.filter(
        reminder_sent = False,
        start__gte = start_window,
        start__lt = end_window,
    )
    for training in trainings:
        send_training_reminder.delay(training.id)

async def get_training_summary():
    now = timezone.now()
    all_trainings = await Training.objects.acount()
    completed_trainings = await Training.objects.filter(is_completed =True).acount()
    upcoming_trainings = await Training.objects.filter(start__gt=now).acount()
    return {'total': all_trainings, 'upcoming': upcoming_trainings, 'completed': completed_trainings}
