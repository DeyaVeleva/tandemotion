
from rest_framework import permissions


class IsAthlete(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.is_authenticated and hasattr(request.user, 'athlete_profile'):
            return True
        return False

class IsCoach(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.user.is_authenticated and hasattr(request.user, 'coach_profile'):
            return True
        return False