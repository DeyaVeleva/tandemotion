from django.urls import path

from api.views import AthleteTrainingsListAPIView, CoachTrainingsListAPIView

urlpatterns = [
    path('api/athlete/trainings/', AthleteTrainingsListAPIView.as_view(), name='athlete-trainings-list'),
    path('api/coach/trainings/', CoachTrainingsListAPIView.as_view(), name='coach-trainings-list'),
]