from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView
from django.db.models import Q
from coaching.models import Competition
from reviews.forms import AthleteReflectionForm
from reviews.models import AthleteReflection
from trainings.models import Training


class AthleteReflectionListView(LoginRequiredMixin,ListView):
    model = AthleteReflection
    template_name = 'reviews/review_list.html'
    context_object_name = 'reviews'

    def get_queryset(self):
        self.training = get_object_or_404(Training, pk=self.kwargs['training_pk'])
        return AthleteReflection.objects.filter(author = self.request.user.athlete_profile).order_by('-created_at')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Athlete reflection'
        context['page_description'] = 'A dedicated space to process training sessions and games. Use this page to track what went well, learn from mistakes, and set a clear focus for your next workout.'
        context['training'] = self.training
        return context

class MyReflectionsListView(LoginRequiredMixin, ListView):
    model = AthleteReflection
    template_name = 'profiles/dashboards/athlete/athlete_reflections.html'
    context_object_name = 'reflections'
    def get_queryset(self):
        return AthleteReflection.objects.filter(author = self.request.user.athlete_profile).order_by('-created_at')

class AthleteReflectionDetailView(LoginRequiredMixin, DetailView):
    model = AthleteReflection
    template_name = 'reviews/review_details.html'
    context_object_name = 'review'
    def get_queryset(self):
        return AthleteReflection.objects.filter(
            Q(author__user=self.request.user) | Q(author__coaches__user=self.request.user) ,
            training__pk=self.kwargs['training_pk']
        )
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context


class AthleteReflectionCreateView(LoginRequiredMixin,CreateView):
    model = AthleteReflection
    form_class = AthleteReflectionForm
    template_name = 'reviews/review_form.html'
    def dispatch(self, request, *args, **kwargs):
        self.training = get_object_or_404(Training, pk=kwargs['training_pk'])
        return super().dispatch(request, *args, **kwargs)
    def get_form(self, form_class=None):
        form= super().get_form(form_class)
        form.instance.author = self.request.user.athlete_profile
        form.instance.training = self.training
        return form
    def form_valid(self, form):
        return super().form_valid(form)
    def get_success_url(self):
        return reverse('my-reflection-list')
    def get_context_data(self, **kwargs):
        context =super().get_context_data(**kwargs)
        context['training'] = self.training
        context['page_title'] = 'Add Reflection'
        return context

class AthleteReflectionUpdateView(LoginRequiredMixin, UpdateView):
    model = AthleteReflection
    form_class = AthleteReflectionForm
    template_name = 'reviews/review_form.html'
    def get_queryset(self):
        return AthleteReflection.objects.filter(author = self.request.user.athlete_profile, training__pk = self.kwargs['training_pk'])
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['training'] = self.object.training
        context['review'] = self.object
        context['page_title'] = 'Edit Reflection'
        return context
    def get_success_url(self):
            return reverse_lazy('reflection-detail',  kwargs={'training_pk': self.object.training.pk, 'pk': self.object.pk})

class AthleteReflectionDeleteView(LoginRequiredMixin,DeleteView):
    model = AthleteReflection
    template_name = 'reviews/review_confirm_delete.html'
    def get_success_url(self):
        return reverse('reflection-list', kwargs={'training_pk': self.object.training.pk})
    def get_queryset(self):
        return AthleteReflection.objects.filter(author=self.request.user.athlete_profile, training__pk = self.kwargs['training_pk'])
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url_name'] = 'reflection-detail'
        context['cancel_url_kwargs'] = {'training_pk': self.object.training.pk, 'pk': self.object.pk}
        return context

class AthleteCompetitionReflectionListView(LoginRequiredMixin,ListView):
    model = AthleteReflection
    template_name = 'reviews/review_list.html'
    context_object_name = 'reviews'

    def get_queryset(self):
        self.competition = get_object_or_404(Competition, pk=self.kwargs['competition_pk'])
        return AthleteReflection.objects.filter(author = self.request.user.athlete_profile)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Athlete reflection'
        context['page_description'] = 'A dedicated space to process training sessions and games. Use this page to track what went well, learn from mistakes, and set a clear focus for your next workout.'
        context['competition'] = self.competition
        return context

class AthleteCompetitionReflectionDetailView(LoginRequiredMixin,DetailView):
    model = AthleteReflection
    template_name = 'reviews/review_details.html'
    context_object_name = 'review'

    def get_queryset(self):
        return AthleteReflection.objects.filter(
            Q(author__user=self.request.user) | Q(author__coaches__user=self.request.user),
            competition__pk=self.kwargs['competition_pk']
        )
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context


class AthleteCompetitionReflectionCreateView(LoginRequiredMixin, CreateView):
    model = AthleteReflection
    form_class = AthleteReflectionForm
    template_name = 'reviews/review_form.html'
    def dispatch(self, request, *args, **kwargs):
        self.competition = get_object_or_404(Competition, pk=kwargs.get('competition_pk'))
        return super().dispatch(request, *args, **kwargs)
    def get_form(self, form_class=None):
        form= super().get_form(form_class)
        form.instance.author = self.request.user.athlete_profile
        form.instance.competition = self.competition
        return form
    def form_valid(self, form):
        return super().form_valid(form)
    def get_success_url(self):
        return reverse('my-reflection-list')
    def get_context_data(self, **kwargs):
        context =super().get_context_data(**kwargs)
        context['competition'] = self.competition
        context['page_title'] = 'Add Reflection'
        return context

class AthleteCompetitionReflectionUpdateView(LoginRequiredMixin,UpdateView):
    model = AthleteReflection
    form_class = AthleteReflectionForm
    template_name = 'reviews/review_form.html'
    def get_queryset(self):
        return AthleteReflection.objects.filter(author = self.request.user.athlete_profile, competition__pk=self.kwargs['competition_pk'])
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['competition'] = self.object.competition
        context['review'] = self.object
        context['page_title'] = 'Edit Reflection'
        return context

    def get_success_url(self):
        return reverse_lazy('competition-reflection-detail',  kwargs={'competition_pk': self.object.competition.pk, 'pk': self.object.pk})

class AthleteCompetitionReflectionDeleteView(LoginRequiredMixin,DeleteView):
    model = AthleteReflection
    template_name = 'reviews/review_confirm_delete.html'
    def get_success_url(self):
        return reverse('competition-reflection-list', kwargs={'competition_pk': self.object.competition.pk})
    def get_queryset(self):
        return AthleteReflection.objects.filter(author = self.request.user.athlete_profile, competition__pk=self.kwargs['competition_pk'])
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url_name'] = 'competition-reflection-detail'
        context['cancel_url_kwargs'] = {'competition_pk': self.object.competition.pk, 'pk': self.object.pk}
        return context