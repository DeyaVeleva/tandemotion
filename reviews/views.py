from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import render, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.views.generic import ListView, CreateView, DetailView, UpdateView, DeleteView
from django.db.models import Q
from coaching.models import Competition
from reviews.forms import AthleteReflectionForm, CoachFeedbackForm
from reviews.models import AthleteReflection, CoachFeedback
from reviews.tasks import send_feedback_notification
from trainings.models import Training

# Athlete Views:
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

class MyReflectionsListView(LoginRequiredMixin,UserPassesTestMixin, ListView):
    model = AthleteReflection
    template_name = 'profiles/dashboards/athlete/reflections/athlete_reflections.html'
    context_object_name = 'reflections'
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Athlete').exists()
                and hasattr(self.request.user, 'athlete_profile')
        )
    def get_queryset(self):
        return AthleteReflection.objects.filter(author = self.request.user.athlete_profile).order_by('-created_at')


class AthleteReflectionDetailView(LoginRequiredMixin, DetailView):
    model = AthleteReflection
    template_name = 'profiles/dashboards/athlete/reflections/athlete_reflection_details.html'
    context_object_name = 'review'
    def get_queryset(self):
        return AthleteReflection.objects.filter(
            Q(author__user=self.request.user) | Q(author__coaches__user=self.request.user) ,
            training__pk=self.kwargs['training_pk']
        ).distinct()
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
        context['author'] = self.request.user.athlete_profile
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
    template_name = 'profiles/dashboards/athlete/reflections/athlete_reflection_details.html'
    context_object_name = 'review'

    def get_queryset(self):
        return AthleteReflection.objects.filter(
            Q(author__user=self.request.user) | Q(author__coaches__user=self.request.user),
            competition__pk=self.kwargs['competition_pk']
        ).distinct()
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
        context['author']= self.request.user.athlete_profile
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

class AthleteCoachFeedbackListView(LoginRequiredMixin,UserPassesTestMixin, ListView):
    model = CoachFeedback
    context_object_name = 'feedbacks'
    template_name = 'profiles/dashboards/athlete/feedbacks/athlete_coachfeedbacks_list.html'
    def get_queryset(self):
        return CoachFeedback.objects.filter(to_athlete = self.request.user.athlete_profile).order_by(
            '-created_at'
        )
    def test_func(self):
        return (self.request.user.groups.filter(name='Athlete').exists() and hasattr(self.request.user, 'athlete_profile'))

class AthleteCoachFeedbackDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = CoachFeedback
    template_name = 'profiles/dashboards/athlete/feedbacks/athlete_coachfeedback_details.html'
    context_object_name = 'review'

    def test_func(self):
        return (
                self.request.user.groups.filter(name='Athlete').exists()
                and hasattr(self.request.user, 'athlete_profile')
        )

    def get_queryset(self):
        return CoachFeedback.objects.filter(
            author__in=self.request.user.athlete_profile.coaches.all(),
        ).distinct()


# Coach View

class CoachReflectionsListView(LoginRequiredMixin,UserPassesTestMixin, ListView):
    model = AthleteReflection
    template_name = 'profiles/dashboards/coach/reflections/coach_athletereflections_list.html'
    context_object_name = 'reflections'

    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )

    def get_queryset(self):
        return AthleteReflection.objects.filter(author__in=self.request.user.coach_profile.athletes.all()).select_related('author').order_by('-created_at')


class CoachTrainingReflectionDetailView(LoginRequiredMixin,UserPassesTestMixin, DetailView):
    model = AthleteReflection
    template_name = 'profiles/dashboards/coach/reflections/coach_athletereflection_details.html'
    context_object_name = 'review'

    def test_func(self):
        return (
            self.request.user.groups.filter(name='Coach').exists()
            and hasattr(self.request.user, 'coach_profile')
        )
    def get_queryset(self):
        return AthleteReflection.objects.filter(
           author__in=self.request.user.coach_profile.athletes.all(),
            training__pk=self.kwargs['training_pk']
        )


class CoachCompetitionReflectionDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = AthleteReflection
    template_name = 'profiles/dashboards/coach/reflections/coach_athletereflection_details.html'
    context_object_name = 'review'

    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )

    def get_queryset(self):
        return AthleteReflection.objects.filter(
            author__in=self.request.user.coach_profile.athletes.all(),
            competition__pk=self.kwargs['competition_pk']
        )

class CoachFeedbackListView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = CoachFeedback
    context_object_name = 'feedbacks'
    template_name = 'profiles/dashboards/coach/feedbacks/coach_coachfeedbacks_list.html'

    def test_func(self):
        return (self.request.user.groups.filter(name='Coach').exists() and hasattr(self.request.user, 'coach_profile'))

    def get_queryset(self):
        return CoachFeedback.objects.filter(author=self.request.user.coach_profile).order_by(
            '-created_at'
        )

class CoachFeedbackDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = CoachFeedback
    template_name = 'profiles/dashboards/coach/feedbacks/coach_feedback_details.html'
    context_object_name = 'review'

    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )

    def get_queryset(self):
        return CoachFeedback.objects.filter(
            author=self.request.user.coach_profile,
            pk=self.kwargs['pk']
        ).distinct()

class CoachFeedbackCreateView(LoginRequiredMixin, CreateView):
    model = CoachFeedback
    form_class = CoachFeedbackForm
    template_name = 'profiles/dashboards/coach/feedbacks/coach_feedback_form.html'
    def dispatch(self, request, *args, **kwargs):
        if not hasattr(request.user, 'coach_profile'):
            raise PermissionDenied
        self.reflection = get_object_or_404(AthleteReflection, pk=kwargs.get('pk'), author__in=request.user.coach_profile.athletes.all())
        return super().dispatch(request, *args, **kwargs)
    def get_success_url(self):
        return reverse('coach-feedback-details', kwargs={'pk': self.object.pk})
    def get_context_data(self, **kwargs):
        context =super().get_context_data(**kwargs)
        context['reflection'] = self.reflection
        context['page_title'] = 'Give Feedback'
        return context
    def get_form(self, form_class = None):
        form = super().get_form(form_class)
        form.instance.author = self.request.user.coach_profile
        form.instance.reflection = self.reflection
        form.instance.to_athlete = self.reflection.author
        if self.reflection.competition:
            form.instance.competition = self.reflection.competition
        elif self.reflection.training:
            form.instance.training = self.reflection.training
        return form
    def form_valid(self, form):
        response = super().form_valid(form)
        transaction.on_commit(
            lambda :send_feedback_notification.delay(
                self.object.author.pk,
                self.object.to_athlete.pk,
            )
        )
        return response

class CoachFeedbackUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = CoachFeedback
    form_class = CoachFeedbackForm
    template_name = 'profiles/dashboards/coach/feedbacks/coach_feedback_form.html'

    def get_queryset(self):
        return CoachFeedback.objects.filter(author=self.request.user.coach_profile,
                                                pk=self.kwargs['pk'])
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
            and hasattr(self.request.user, 'coach_profile')
        )
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reflection'] = self.object.reflection
        context['page_title'] = 'Edit Feedback'
        context['review'] = self.object
        return context

    def get_success_url(self):
        return reverse_lazy('coach-feedback-details', kwargs={'pk': self.object.pk})

class CoachFeedbackDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = CoachFeedback
    success_url = reverse_lazy('coach-feedback-list')
    template_name = 'reviews/review_confirm_delete.html'

    def get_queryset(self):
        return CoachFeedback.objects.filter(author=self.request.user.coach_profile,
                                                pk=self.kwargs['pk'])
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
            and hasattr(self.request.user, 'coach_profile')
        )
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url_name'] = 'coach-feedback-detail'
        context['cancel_url_kwargs'] = {'pk': self.object.pk}
        return context

