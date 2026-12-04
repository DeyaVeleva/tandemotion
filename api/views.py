from rest_framework import generics
from api.permissions import IsAthlete, IsCoach
from api.serializers import TrainingSerializer
from trainings.models import Training


class AthleteTrainingsListAPIView(generics.ListAPIView):
    def get_queryset(self):
        return Training.objects.filter(athletes = self.request.user.athlete_profile)
    serializer_class = TrainingSerializer
    permission_classes = [IsAthlete]

class CoachTrainingsListAPIView(generics.ListAPIView):
    def get_queryset(self):
        return Training.objects.filter(coaches = self.request.user.coach_profile)
    serializer_class = TrainingSerializer
    permission_classes = [IsCoach]


