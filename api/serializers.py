from rest_framework import serializers
from profiles.models import CoachProfile, AthleteProfile

from trainings.models import Training


class TrainingCoachSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoachProfile
        fields = ['id', 'first_name', 'last_name', 'specialty']

class TrainingAthleteSerializer(serializers.ModelSerializer):
    class Meta:
        model = AthleteProfile
        fields=['id', 'first_name', 'last_name']

class TrainingSerializer(serializers.ModelSerializer):
    coaches = TrainingCoachSerializer(many=True, read_only=True)
    athletes = TrainingAthleteSerializer(many = True, read_only = True)
    class Meta:
        model = Training
        fields = ['id', 'title', 'start', 'finish', 'location', 'description', 'coaches', 'athletes']
        read_only_fields = ['id','title', 'start', 'finish', 'location', 'description']

