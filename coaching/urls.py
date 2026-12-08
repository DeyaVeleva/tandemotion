

from django.urls import path, include

from coaching.views import CompetitionListView, CompetitionDetailView, CompetitionUpdateView, \
    CompetitionDeleteView, MessageListView, MessageDetailView

urlpatterns = [
    path('competitions/', include([
        path('', CompetitionListView.as_view(), name='competition-list'),
        path('<int:pk>/', CompetitionDetailView.as_view(), name='competition-detail'),
        path('edit/<int:pk>/', CompetitionUpdateView.as_view(), name='competition-edit'),
        path('delete/<int:pk>/', CompetitionDeleteView.as_view(), name='competition-delete'),
    ])),
    path('dashboard/messages/', include([
        path('', MessageListView.as_view(), name='message-list'),
        path('<int:pk>/', MessageDetailView.as_view(), name='message-detail'),
    ])),
]