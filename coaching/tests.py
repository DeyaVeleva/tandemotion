from datetime import timedelta

from django.contrib.auth.models import Group
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from coaching.models import Assignment, AssignmentCompletion, Message
from profiles.models import CoachProfile, AthleteProfile
from reviews.tests import ModelUser


class CoachingModelsTests(TestCase):
    def setUp(self):
        self.athlete_group, _ = Group.objects.get_or_create(name='Athlete')
        self.coach_group, _ = Group.objects.get_or_create(name='Coach')

        self.coach_user = ModelUser.objects.create_user(
            username='Testing',
            email='test@gmail.com',
            password='pa#rolaT3t7'
        )
        self.coach = CoachProfile.objects.create(
            user=self.coach_user,
            first_name='Valid',
            last_name='Data',
            sport='Sport',
            date_of_birth='2000-01-01',
            specialty='SKILL_COACH',
        )
        self.athlete_user = ModelUser.objects.create_user(
            username='athlete',
            email='athlete@gmail.com',
            password='Pass#123'
        )
        self.athlete = AthleteProfile.objects.create(
            user=self.athlete_user,
            first_name='Vali',
            last_name='Dat',
            sport='Sport',
            date_of_birth='2000-01-01',
            main_competition_category='U20',
            other_competition_categories='U21',
        )
        tomorrow = timezone.now() + timedelta(days=1)

    def test_assignment_completion_is_not_unique(self):
        assignment = Assignment.objects.create(
            title='Running Practice',
            coach=self.coach,
            description='Complete the running practice.',
            deadline=timezone.now() + timedelta(days=7),
        )
        AssignmentCompletion.objects.create(
            assignment=assignment,
            athlete=self.athlete,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AssignmentCompletion.objects.create(
                    assignment=assignment,
                    athlete=self.athlete,
                )

    def test_message_creation_valid(self):
        message = Message.objects.create(
            title='Running Practice',
            message='Complete the running practice.',
            coach=self.coach,
        )
        message.athletes.add(self.athlete)
        self.assertEqual(message.message, 'Complete the running practice.')
        self.assertEqual(message.coach, self.coach)
        self.assertIn( self.athlete,message.athletes.all())
        self.assertEqual(message.title, 'Running Practice')

