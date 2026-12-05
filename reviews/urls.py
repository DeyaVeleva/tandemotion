from django.urls import path, include
from reviews.views import AthleteReflectionListView, AthleteReflectionDetailView, AthleteReflectionCreateView, \
    AthleteReflectionUpdateView, AthleteReflectionDeleteView, MyReflectionsListView, \
    AthleteCompetitionReflectionListView, AthleteCompetitionReflectionDetailView, \
    AthleteCompetitionReflectionCreateView, AthleteCompetitionReflectionUpdateView, \
    AthleteCompetitionReflectionDeleteView

urlpatterns =[
    path('training/<int:training_pk>/reflections/', include([
        path ('', AthleteReflectionListView.as_view(), name='reflection-list'),
        path('<int:pk>/', AthleteReflectionDetailView.as_view(), name='reflection-detail'),
        path('add/', AthleteReflectionCreateView.as_view(), name='reflection-add'),

        path('edit/<int:pk>/', AthleteReflectionUpdateView.as_view(), name='reflection-edit'),
        path('delete/<int:pk>', AthleteReflectionDeleteView.as_view(), name='reflection-delete'),
    ]) ),
    path('competition/<int:competition_pk>/reflections/', include([
        path ('', AthleteCompetitionReflectionListView.as_view(), name='competition-reflection-list'),
        path('<int:pk>/', AthleteCompetitionReflectionDetailView.as_view(), name='competition-reflection-detail'),
        path('add/', AthleteCompetitionReflectionCreateView.as_view(), name='competition-reflection-add'),

        path('edit/<int:pk>/', AthleteCompetitionReflectionUpdateView.as_view(), name='competition-reflection-edit'),
        path('delete/<int:pk>', AthleteCompetitionReflectionDeleteView.as_view(), name='competition-reflection-delete'),
    ]) ),
    path('my-reflections/', MyReflectionsListView.as_view(), name='my-reflection-list'),
]