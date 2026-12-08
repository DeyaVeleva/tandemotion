from datetime import timedelta, date, time

from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.test import TestCase
from coaching.models import Competition
from profiles.models import CoachProfile, AthleteProfile
from reviews.forms import CoachFeedbackForm
from reviews.models import AthleteReflection, CoachFeedback
from trainings.models import Training

ModelUser = get_user_model()

class ReviewsModulesAndFormsTest(TestCase):
    def setUp(self):
        self.coach_user=ModelUser.objects.create_user(
            username='Testing',
            email='test@gmail.com',
            password='pa#rolaT3t7'
        )
        self.coach =CoachProfile.objects.create(
            user=self.coach_user,
            first_name='Valid',
            last_name='Data',
            sport='Sport',
            date_of_birth='2000-01-01',
            specialty='SKILL_COACH',
        )
        self.athlete_user=ModelUser.objects.create_user(
            username='athlete',
            email='athlete@gmail.com',
            password='Pass#123'
        )
        self.athlete = AthleteProfile.objects.create(
            user=self.athlete_user,
            first_name='Valid',
            last_name='Data',
            sport='Sport',
            date_of_birth='2000-01-01',
            main_competition_category='U20',
            other_competition_categories='U21',
        )
        tomorrow = timezone.now() + timedelta(days=1)
        self.training = Training.objects.create(
            title='Train',
            start=tomorrow.replace(hour=10,minute=0,second=0, microsecond=0),
            finish=time(12,0),
            types='Speed',
        )
        self.competition = Competition.objects.create(
            name = 'Bul Cup',
            date = date.today() + timedelta(days=10),
        )

    def test_athlete_reflection_with_valid_data(self):
        reflection = AthleteReflection(
            title = 'Some Review',
            training = self.training,
            rating = 9,
            main_goals='Improve',
            reflection="Great",
            author=self.athlete,
        )
        reflection.full_clean()
        reflection.save()

        self.assertEqual(reflection.rating, 9)
        self.assertEqual(reflection.training.title, 'Train')

    def test_athlete_reflection_rating_validators(self):
        low_rating = AthleteReflection(
            title='Some Review',
            training=self.training,
            rating=0,
            main_goals='Improve',
            reflection="Great",
            author=self.athlete,
        )
        with self.assertRaises(ValidationError):
            low_rating.full_clean()

        high_rating = AthleteReflection(
            title='Some Review',
            training=self.training,
            rating=11,
            main_goals='Improve',
            reflection="Great",
            author=self.athlete,
        )
        with self.assertRaises(ValidationError):
            high_rating.full_clean()

    def test_athlete_competition_reflection_duplicate(self):
        AthleteReflection.objects.create(
            title='Some Review',
            competition=self.competition,
            rating=7,
            main_goals='Improve',
            reflection="Great",
            author=self.athlete,
        )
        duplicate_competition = AthleteReflection(
            title='The Same Competition',
            competition=self.competition,
            rating=7,
            main_goals='Improve 1',
            reflection="Great 1",
            author=self.athlete,
        )
        with self.assertRaises(ValidationError) as exe:
            duplicate_competition.full_clean()
        self.assertIn(
            'You have already written a reflection for this competition!',
                      str(exe.exception  )
        )

    def test_coach_feedback_for_valid_and_invalid(self):
        valid_form = CoachFeedbackForm(
            data={
                'title':'Well Done',
                'feedback':'testing',

            },
            instance=CoachFeedback(training=self.training)
        )
        self.assertTrue(valid_form.is_valid())
        invalid_form = CoachFeedbackForm(
            data={
                'title':'',
                'feedback':'',

            },
        instance = CoachFeedback(training=self.training),
        )
        self.assertFalse(invalid_form.is_valid())
        self.assertIn('Please, enter a title.', invalid_form.errors['title'])
        self.assertIn('Please, enter a feedback.', invalid_form.errors['feedback'])

class AthleteReflectionViewTest(TestCase):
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
        self.training = Training.objects.create(
            title='Train',
            start=tomorrow.replace(hour=10, minute=0, second=0, microsecond=0),
            finish=time(12, 0),
            types='Speed',
        )
        self.competition = Competition.objects.create(
            name='Bul Cup',
            date=date.today() + timedelta(days=10),
        )
        self.athlete_user.groups.add(self.athlete_group)
        self.coach_user.groups.add(self.coach_group)

        self.athlete.coaches.add(self.coach)

    def test_my_reflections_list_view_permissions(self):
        url = reverse('my-reflection-list')

        res_at = self.client.get(url)
        self.assertEqual(res_at.status_code, 302)
        self.client.login(username='Testing', password='pa#rolaT3t7')
        res_coach = self.client.get(url)
        self.assertEqual(res_coach.status_code, 404)

        self.client.login(username='athlete', password='Pass#123')
        res_ath = self.client.get(url)
        self.assertEqual(res_ath.status_code, 200)

    def test_athlete_cannot_update_or_delete_another_athletes_reflection(self):
        reflection = AthleteReflection.objects.create(
            title='Private Reflection',
            training=self.training,
            rating=8,
            main_goals='Improve speed',
            reflection='Good training',
            author=self.athlete,
        )
        other_user = ModelUser.objects.create_user(
            username='other_athlete',
            email='other@gmail.com',
            password='Pass#123'
        )
        other_athlete = AthleteProfile.objects.create(
            user=other_user,
            first_name='Other',
            last_name='Athlete',
            sport='Sport',
            date_of_birth='2001-01-01',
            main_competition_category='U20',
            other_competition_categories='U21',
        )
        self.athlete_user.groups.add(self.athlete_group)
        other_user.groups.add(self.athlete_group)

        self.client.login(username='other_athlete', password='Pass#123')

        update_url = reverse(
            'reflection-edit',
            kwargs={
                'training_pk': self.training.pk,
                'pk': reflection.pk
            }
        )
        #update another's reflection
        response_update = self.client.post(update_url, data={
            'title': 'Title',
            'rating': 10,
            'main_goals': 'Changed',
            'reflection': 'Changed text',
        })

        self.assertEqual(response_update.status_code, 404)

        reflection.refresh_from_db()
        self.assertEqual(reflection.title, 'Private Reflection')

        # delete another athlete's reflection
        delete_url = reverse(
            'reflection-delete',
            kwargs={
                'training_pk': self.training.pk,
                'pk': reflection.pk
            }
        )

        response_delete = self.client.post(delete_url)

        self.assertEqual(response_delete.status_code, 404)

        self.assertTrue(
            AthleteReflection.objects.filter(pk=reflection.pk).exists()
        )