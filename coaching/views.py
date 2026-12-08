from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.messages.context_processors import messages
from django.urls import reverse_lazy
from django.views.generic import ListView, UpdateView, DeleteView, DetailView, CreateView
from coaching.forms import CompetitionForm
from coaching.models import Competition, Message


# Public Competitions Views
class CompetitionListView(ListView):
    model = Competition
    template_name = 'coaching/public/competitions/competition_list.html'
    context_object_name = 'competitions'
    def get_context_data(self,**kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Competitions'
        context['page_description'] = 'Competition list.'
        return context

class CompetitionDetailView(DetailView):
    model = Competition
    template_name = 'coaching/public/competitions/competition_details.html'
    context_object_name = 'competition'
    def get_context_data(self,**kwargs):
        context=super().get_context_data(**kwargs)
        return context

class CompetitionUpdateView(UpdateView):
    model = Competition
    form_class = CompetitionForm
    template_name = 'profiles/dashboards/coach/competitions/coach_competition_form.html'
    def get_success_url(self):
        return reverse_lazy('competition-detail', kwargs={'pk': self.object.pk})

class CompetitionDeleteView(DeleteView):
    model = Competition
    template_name = 'shared/confirm_delete.html'
    success_url = reverse_lazy('competition-list')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url_name'] = 'competition-detail'
        return context

class MessageListView(LoginRequiredMixin,ListView):
    model = Message
    template_name = 'coaching/messages/message_list.html'
    context_object_name = 'messages'
    def get_queryset(self):
        messages = Message.objects.none()
        if hasattr(self.request.user, 'coach_profile'):
            messages |=Message.objects.filter(
                coach=self.request.user.coach_profile
            )
        if hasattr(self.request.user, 'athlete_profile'):
            messages |= Message.objects.filter(
                athletes=self.request.user.athlete_profile
            )
        return messages.distinct()

class MessageDetailView(LoginRequiredMixin,DetailView):
    model = Message
    template_name = 'coaching/messages/message_detail.html'
    context_object_name = 'message'
    def get_queryset(self):
        messages = Message.objects.none()
        if hasattr(self.request.user, 'coach_profile'):
            messages |= Message.objects.filter(
                coach=self.request.user.coach_profile
            )
        if hasattr(self.request.user, 'athlete_profile'):
            messages |= Message.objects.filter(
                athletes=self.request.user.athlete_profile
            )
        return messages.distinct()
