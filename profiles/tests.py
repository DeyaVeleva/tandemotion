
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import Group
from profiles.forms import User
from profiles.models import AthleteProfile, CoachProfile


class UserModelTest(TestCase):
    def test_user_create_with_valid_data(self):
        user = User.objects.create_user(
            username='Testing',
            email='test@gmail.com',
            password='pa#rolaT3t7'
        )
        self.assertIsNotNone(user)
        self.assertEqual(user.email, 'test@gmail.com')
        self.assertEqual(user.username, 'Testing')
        self.assertTrue(user.check_password('pa#rolaT3t7'))

class ProfileTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='Testing',
            email='test@gmail.com',
            password='pa#rolaT3t7'
        )

        self.url = reverse('complete-profile')

    def test_authenticated_user_can_access_view(self):
        self.client.login(username='Testing', password='pa#rolaT3t7')
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)

    def test_create_athlete_profile_with_valid_data(self):
        self.client.login(username='Testing', password='pa#rolaT3t7')
        athlete_group, created = Group.objects.get_or_create(name='Athlete')
        self.user.groups.add(athlete_group)
        response = self.client.post(self.url, data={
            'first_name': 'Valid',
            'last_name': 'Data',
            'sport' : 'Sport',
            'date_of_birth' : '2010-01-01',
            'main_competition_category': 'U20',
            'other_competition_categories': 'U21',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(AthleteProfile.objects.filter(user=self.user).exists())
        profile = AthleteProfile.objects.get(user=self.user)
        self.assertEqual(profile.first_name, 'Valid')
        self.assertEqual(profile.email, self.user.email)

    def test_create_coach_profile_with_invalid_age(self):
        self.client.login(username='Testing', password='pa#rolaT3t7')
        coach_group, created = Group.objects.get_or_create(name='Coach')
        self.user.groups.add(coach_group)
        response = self.client.post(self.url, data={
            'first_name': 'Valid',
            'last_name': 'Data',
            'sport': 'Sport',
            'date_of_birth': '2010-01-01', #Under 18
            'specialty': 'SKILL_COACH',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(CoachProfile.objects.filter(user=self.user).exists())

    def test_create_coach_profile_with_valid_age(self):
        self.client.login(username='Testing', password='pa#rolaT3t7')
        coach_group, created = Group.objects.get_or_create(name='Coach')
        self.user.groups.add(coach_group)
        response = self.client.post(self.url, data={
            'first_name': 'Valid',
            'last_name': 'Data',
            'sport': 'Sport',
            'date_of_birth': '2000-01-01',
            'specialty': 'SKILL_COACH',
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(CoachProfile.objects.filter(user=self.user).exists())

    def test_user_with_both_profiles_is_redirected_home(self):
        self.client.login(username='Testing', password='pa#rolaT3t7')
        coach_group, created = Group.objects.get_or_create(name='Coach')
        athlete_group, created = Group.objects.get_or_create(name='Athlete')
        self.user.groups.add(athlete_group, coach_group)

        AthleteProfile.objects.create(
            user=self.user,
            first_name='Valid',
            last_name= 'Data',
            sport= 'Sport',
            date_of_birth= '2000-01-01',
            main_competition_category= 'U20',
            other_competition_categories='U21',
            )
        CoachProfile.objects.create(
            user=self.user,
            first_name= 'Valid',
            last_name= 'Data',
            sport= 'Sport',
            date_of_birth= '2000-01-01',
            specialty= 'SKILL_COACH',
        )
        self.assertEqual(AthleteProfile.objects.filter(user=self.user).count(), 1)
        self.assertTrue(CoachProfile.objects.filter(user=self.user).exists())
        response = self.client.get(self.url)
        self.assertEqual(response.url, reverse('home'))

