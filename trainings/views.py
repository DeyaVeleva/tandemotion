from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, UpdateView, DeleteView
from trainings.forms import TrainingForm
from trainings.models import Training
from asgiref.sync import async_to_sync
from trainings.tasks import get_training_summary


class TrainingListView(ListView):
    model = Training
    template_name = 'trainings/public/training_list.html'
    context_object_name = 'trainings'
    def get_context_data(self, **kwargs):
        context = super(TrainingListView, self).get_context_data(**kwargs)
        context[ 'page_title'] = 'Trainings'
        context['page_description'] = 'Training list.'
        context['training_summary'] = async_to_sync(get_training_summary)()
        return context

class TrainingDetailView(DetailView):
    model = Training
    template_name = 'trainings/public/training_details.html'
    context_object_name = 'training'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context

class TrainingUpdateView(UpdateView):
    model = Training
    form_class = TrainingForm
    template_name = 'trainings/public/../templates/profiles/dashboards/coach/trainings/coach_training_form.html'
    def get_success_url(self):
        return reverse_lazy('training-detail', kwargs={'pk': self.object.pk})

class TrainingDeleteView(DeleteView):
    model = Training
    template_name = 'shared/confirm_delete.html'
    success_url = reverse_lazy('training-list')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url_name'] = 'training-detail'
        return context