from django.contrib.auth.views import LogoutView
from django.urls import path, include
from profiles.views import home_page_view, AthleteProfileDetailView, CoachProfileDetailView, AthleteProfileListView, \
    CoachProfileListView, AthleteProfileCreateView, CoachProfileCreateView, AthleteProfileUpdateView, \
    CoachProfileUpdateView, AthleteProfileDeleteView, CoachProfileDeleteView, register_view, complete_profile_view, \
    add_role_view, AthleteDashboardView, CoachDashboardView, AthleteTrainingsView, CoachTrainingsView, \
    AthleteTrainingDetailView, CoachTrainingDetailView, AthleteCompetitionsView, AthleteCompetitionDetailView, \
    CoachCompetitionsView, CoachCompetitionDetailView, AthleteCoachesView, CoachAthletesView, CoachAddAthletesView, \
    CoachRemoveAthletesView, CoachAssignmentsView, CoachCompetitionsCreateView
from django.contrib.auth import views as auth_views

urlpatterns = [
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
            path('coach/', CoachTrainingsView.as_view(), name='coach-dashboard-trainings'),
            path('coach/<int:pk>/', CoachTrainingDetailView.as_view(), name='coach-training-details'),
        ])),
        path('competitions/', include([
            path('athlete/', AthleteCompetitionsView.as_view(), name='athlete-dashboard-competitions'),
            path('athlete/<int:pk>/', AthleteCompetitionDetailView.as_view(), name='athlete-competition-details'),
            path('coach/', CoachCompetitionsView.as_view(), name='coach-dashboard-competitions'),
            path('coach/<int:pk>', CoachCompetitionDetailView.as_view(), name='coach-competition-details'),
            path('coach/create', CoachCompetitionsCreateView.as_view(), name='coach-competition-create'),

        ])),
        path('assignments/', include([
            path('coach/', CoachAssignmentsView.as_view(), name='coach-dashboard-assignments'),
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