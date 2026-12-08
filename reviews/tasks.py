from celery import shared_task
from profiles.models import AthleteProfile, CoachProfile
from coaching.models import Message

@shared_task
def send_feedback_notification(coach_id,athlete_id):
    coach = CoachProfile.objects.get(pk=coach_id)
    athlete = AthleteProfile.objects.get(pk=athlete_id)
    message = Message.objects.create(
        coach=coach,
        title = 'New Coaching Feedback',
        message = f"Coach {coach} has submitted a new feedback.",
    )
    message.athletes.add(athlete)
