from django.contrib.auth.views import LogoutView
from django.urls import path, include
from profiles.views import home_page_view, AthleteProfileDetailView, CoachProfileDetailView, AthleteProfileListView, \
    CoachProfileListView, AthleteProfileCreateView, CoachProfileCreateView, AthleteProfileUpdateView, \
    CoachProfileUpdateView, AthleteProfileDeleteView, CoachProfileDeleteView, register_view, complete_profile_view, \
    add_role_view, AthleteDashboardView, CoachDashboardView, AthleteTrainingsView, CoachTrainingsView, \
    AthleteTrainingDetailView, CoachTrainingDetailView, AthleteCompetitionsView, AthleteCompetitionDetailView, \
    CoachCompetitionsView, CoachCompetitionDetailView, AthleteCoachesView, CoachAthletesView, CoachAddAthletesView, \
    CoachRemoveAthletesView, CoachAssignmentsView, CoachCompetitionsCreateView, CoachTrainingsCreateView, \
    CoachAssignmentsCreateView, CoachAssignmentsDetailView, AthleteAssignmentsView, AthleteAssignmentsDetailView, \
    CoachTrainingsUpdateView, CoachTrainingsDeleteView, ConfirmDeleteView, CoachCompetitionUpdateView, \
    CoachCompetitionDeleteView
from django.contrib.auth import views as auth_views

from reviews.views import MyReflectionsListView, CoachReflectionsListView, \
    CoachTrainingReflectionDetailView, CoachCompetitionReflectionDetailView, CoachFeedbackListView, \
    AthleteCoachFeedbackListView, CoachFeedbackDetailView, CoachFeedbackCreateView, CoachFeedbackUpdateView, \
    CoachFeedbackDeleteView, AthleteCoachFeedbackDetailView

urlpatterns = [
    path('delete/<int:pk>/confirm/', ConfirmDeleteView.as_view(), name='confirm-delete'),
    path('register/', register_view, name='register'),
    path('complete-profile/', complete_profile_view, name='complete-profile'),
    path('add-role/',  add_role_view, name='add-role'),
    path('login/', auth_views.LoginView.as_view(
        template_name='registration/login.html'
    ), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),

    path('dashboard/', include([
        path('athlete/', AthleteDashboardView.as_view(), name='athlete-profile-dashboard'),
        path('athlete/coaches/', AthleteCoachesView.as_view(), name='athlete-coaches-dashboard'),
        path('coach/', CoachDashboardView.as_view(), name='coach-profile-dashboard'),
        path('coach/athletes/', CoachAthletesView.as_view(), name = 'coach-athletes-dashboard'),
        path('coach/athletes/add/', CoachAddAthletesView.as_view(), name = 'coach-athletes-add-dashboard'),
        path('coach/athletes/delete/', CoachRemoveAthletesView.as_view(), name = 'coach-athletes-delete-dashboard'),
        path('trainings/', include([
            path('athlete/', AthleteTrainingsView.as_view(), name='athlete-dashboard-trainings'),
            path('athlete/<int:pk>/', AthleteTrainingDetailView.as_view(), name='athlete-training-details'),
            path('coach/', include([
                path('', CoachTrainingsView.as_view(), name='coach-dashboard-trainings'),
                path('<int:pk>/', CoachTrainingDetailView.as_view(), name='coach-training-details'),
                path('create/', CoachTrainingsCreateView.as_view(), name='coach-training-create'),
                path('edit/<int:pk>/', CoachTrainingsUpdateView.as_view(), name='coach-trainings-update'),
                path('delete/<int:pk>/', CoachTrainingsDeleteView.as_view(), name='coach-trainings-delete'),
            ])),
        ])),
        path('competitions/', include([
            path('athlete/', AthleteCompetitionsView.as_view(), name='athlete-dashboard-competitions'),
            path('athlete/<int:pk>/', AthleteCompetitionDetailView.as_view(), name='athlete-competition-details'),
            path('coach/', CoachCompetitionsView.as_view(), name='coach-dashboard-competitions'),
            path('coach/<int:pk>/', CoachCompetitionDetailView.as_view(), name='coach-competition-details'),
            path('coach/edit/<int:pk>/', CoachCompetitionUpdateView.as_view(), name='coach-competition-update'),
            path('coach/delete/<int:pk>', CoachCompetitionDeleteView.as_view(), name='coach-competition-delete'),
            path('coach/create/', CoachCompetitionsCreateView.as_view(), name='coach-competition-create'),

        ])),
        path('assignments/', include([
            path('coach/', CoachAssignmentsView.as_view(), name='coach-dashboard-assignments'),
            path('coach/create/', CoachAssignmentsCreateView.as_view(), name='coach-assignments-create' ),
            path('coach/<int:pk>/', CoachAssignmentsDetailView.as_view(), name='coach-assignments-details' ),

            path('athlete/', AthleteAssignmentsView.as_view(), name='athlete-dashboard-assignments'),
            path('athlete/<int:pk>/', AthleteAssignmentsDetailView.as_view(), name='athlete-assignment-details' ),
        ])),
        path('my-reflections/', MyReflectionsListView.as_view(), name='my-reflection-list'),
        path('reflections/', include([
            path('coach/', CoachReflectionsListView.as_view(), name='coach-reflection-list'),
            path('coach/training_reflection/<int:training_pk>/<int:pk>/', CoachTrainingReflectionDetailView.as_view(), name='coach-training-reflection'),
            path('coach/competition_reflection/<int:competition_pk>/<int:pk>/', CoachCompetitionReflectionDetailView.as_view(), name='coach-competition-reflection'),
        ])),

        path('feedbacks/', include([
            path('coach', CoachFeedbackListView.as_view(), name='coach-dashboard-feedbacks'),
            path('coach/<int:pk>/', CoachFeedbackDetailView.as_view(), name='coach-feedback-details'),
            path('coach/create/<int:pk>/', CoachFeedbackCreateView.as_view(), name='coach-feedback-create'),
            path('coach/edit/<int:pk>/', CoachFeedbackUpdateView.as_view(), name='coach-feedback-edit'),
            path('coach/delete/<int:pk>/', CoachFeedbackDeleteView.as_view(), name='coach-feedback-delete'),
            path('athlete/', AthleteCoachFeedbackListView.as_view(), name='athlete-dashboard-feedbacks'),
            path('athlete/<int:pk>', AthleteCoachFeedbackDetailView.as_view(), name='athlete-feedback-details'),
        ]))
    ])),
    path('athletes/', include([
        path('', AthleteProfileListView.as_view(), name = 'athletes-list' ),
        path('<int:pk>/', AthleteProfileDetailView.as_view(), name="athlete-details"),
        path('add/', AthleteProfileCreateView.as_view(), name='athlete-add'),
        path('edit/<int:pk>/', AthleteProfileUpdateView.as_view(), name='athlete-edit'),
        path('delete/<int:pk>/', AthleteProfileDeleteView.as_view(), name='athlete-delete'),
    ])),
    path('coaches/', include([
        path('', CoachProfileListView.as_view(), name = 'coaches-list' ),
        path('<int:pk>/', CoachProfileDetailView.as_view(), name="coach-details"),
        path('add/', CoachProfileCreateView.as_view(), name='coach-add'),
        path('edit/<int:pk>/', CoachProfileUpdateView.as_view(), name='coach-edit'),
        path('delete/<int:pk>/', CoachProfileDeleteView.as_view(), name='coach-delete'),
    ])),

]