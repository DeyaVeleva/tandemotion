from datetime import timedelta, time

from django.test import TestCase
from django.utils import timezone

from profiles.models import User, AthleteProfile, CoachProfile
from trainings.forms import TrainingForm, TrainingAttendanceForm
from trainings.models import TrainingAttendance, Training


class TrainingModuleTest(TestCase):
    def setUp(self):
        self.coach_user = User.objects.create_user(
            username='coach',
            email='coach@email.com',
            password='Pass#123'
        )
        self.coach = CoachProfile.objects.create(
            user=self.coach_user,
            first_name='Valid',
            last_name='Data',
            sport='Sport',
            date_of_birth='2000-01-01',
            specialty='SKILL_COACH',
        )

        self.athlete_user = User.objects.create_user(
            username='athlete',
            email='athlete@gmail.com',
            password='Pass#123'
        )
        self.athlete = AthleteProfile.objects.create(
            user=self.athlete_user,
            first_name='Test',
            last_name='Testing',
            sport='Sport',
            date_of_birth='2000-01-01',
            main_competition_category='U20',
            other_competition_categories='U21',
        )
        tomorrow = timezone.now() + timedelta(days=1)
        self.valid_start = tomorrow.replace(hour=10, minute=0, second=0, microsecond=0)
        self.valid_finish = time(12,0)

    def test_create_training_with_valid_data(self):
        training = Training.objects.create(
            title='Morning',
            start=self.valid_start,
            finish=self.valid_finish,
            types='Speed',
        )
        training.coaches.add(self.coach)
        training.athletes.add(self.athlete)
        self.assertEqual(training.coaches.count(),1)
        self.assertEqual(training.athletes.count(), 1)
        self.assertFalse(training.is_completed)


    def test_training_form_start_in_past_invalid(self):
        past_start=timezone.now() - timedelta(hours=3)
        finish = timezone.now() + timedelta(hours=3)
        form = TrainingForm(
            data={
                'title': 'Morning',
                'start': past_start, #invalid
                'finish': finish,
                'type': 'Speed',
                'coaches': [self.coach.pk],
                'athletes': [self.athlete.pk],
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn(
            'Start time must be in the future!',
            form.non_field_errors()
        )

    def test_trainingattendance_form_is_valid(self):
        form = TrainingAttendanceForm(
            data ={
                'attended':True
            }
        )
        self.assertTrue(form.is_valid())
        self.assertTrue(form.cleaned_data['attended'])