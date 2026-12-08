from http.client import responses

from django import forms
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.db.models import Exists, OuterRef, Q, When, F, Value, IntegerField, Case
from django.db.models.aggregates import Count
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy, reverse
from django.utils import timezone
from django.utils.http import urlencode
from django.views import View
from django.views.generic import DetailView, ListView, CreateView, UpdateView, DeleteView, TemplateView

from coaching.forms import CompetitionForm, AssignmentForm, CompetitionDeleteForm
from coaching.models import Competition, Assignment, AssignmentCompletion
from profiles.forms import AthleteProfileForm, CoachProfileForm, RegistrationForm, AddRoleForm
from profiles.models import AthleteProfile, CoachProfile
from django.contrib.auth import login
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import login_required
from reviews.models import AthleteReflection
from trainings.forms import TrainingForm, TrainingDeleteForm
from trainings.models import Training, TrainingAttendance

# Home Page:
def home_page_view(request):

    return render(request, 'home-page/home.html')

# Error Pages:
def custom_404(request, exception):
    return render(request, '404.html', status=404)

class ConfirmDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    template_name = 'shared/confirm_delete.html'

    model_map = {
        'training': (Training, 'coaches__user'),
        'competition': (Competition, 'coaches__user'),
        'coach': (CoachProfile, 'user'),
        'athlete-profile': (AthleteProfile, 'user'),
    }

    allowed_cancel_urls = {
        'coach-training-details': ('coach-training-details', True),
        'coach-athletes-dashboard': ('coach-athletes-dashboard', False),
        'coach-competition-details': ('coach-competition-details', True),
        'coach-profile-dashboard': ('coach-profile-dashboard', False),
        'athlete-profile-dashboard': ('athlete-profile-dashboard', False),
    }

    allowed_success_urls = {
        'coach-dashboard-trainings': 'coach-dashboard-trainings',
        'coach-athletes-dashboard': 'coach-athletes-dashboard',
        'coach-dashboard-competitions': 'coach-dashboard-competitions',
        'coach-profile-dashboard': 'home',
        'athlete-profile-dashboard': 'home',
    }

    def test_func(self):
        if self.request.GET.get('model') == 'athlete':
            return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
            )

        return self.request.user.is_authenticated

    def get_model(self):
        model_key = self.request.GET.get('model')
        entry = self.model_map.get(model_key)

        if not entry:
            raise Http404("Invalid or missing model parameter.")

        return entry

    def get_queryset(self):
        if self.request.GET.get('model') == 'athlete':
            return self.request.user.coach_profile.athletes.all()

        model_class, owner_field = self.get_model()

        return model_class.objects.filter(
            **{owner_field: self.request.user}
        ).distinct()

    def get_object(self, queryset=None):
        if self.request.GET.get('model') == 'athlete':
            queryset = self.get_queryset()
            return get_object_or_404(
                queryset,
                pk=self.kwargs['pk']
            )

        return super().get_object(queryset)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        model_key = self.request.GET.get('model')
        cancel_url_name = self.request.GET.get('cancel_url_name')

        if cancel_url_name not in self.allowed_cancel_urls:
            raise Http404("Invalid cancel URL.")

        url_name, needs_pk = self.allowed_cancel_urls[cancel_url_name]

        context['cancel_url'] = (
            reverse(url_name, kwargs={'pk': self.object.pk})
            if needs_pk
            else reverse(url_name)
        )

        if model_key == 'athlete':
            context['page_title'] = 'Remove Athlete'
            context['confirmation_message'] = 'Are you sure you want to remove'
            context['warning_message'] = (
                'This will disconnect the athlete from your coaching profile. '
                'Their account will not be deleted.'
            )
            context['confirm_button_text'] = 'Yes, remove athlete'

        elif model_key == 'competition':
            context['page_title'] = 'Delete Competition'
            context['confirmation_message'] = 'Are you sure you want to delete'
            context['warning_message'] = (
                'This competition will be permanently deleted.'
            )
            context['confirm_button_text'] = 'Yes, delete competition'

        else:
            context['page_title'] = 'Delete Training'
            context['confirmation_message'] = 'Are you sure you want to delete'
            context['warning_message'] = 'This action cannot be undone.'
            context['confirm_button_text'] = 'Yes, delete training'
        return context
    def get_success_url(self):
        success_url_name = self.request.GET.get('success_url_name')

        return reverse(
            self.allowed_success_urls.get(success_url_name, 'home')
        )

    def post(self, request, *args, **kwargs):
        if request.GET.get('model') == 'athlete':
            athlete = self.get_object()

            request.user.coach_profile.athletes.remove(athlete)

            return redirect(self.get_success_url())

        return self.delete(request, *args, **kwargs)
# Athlete Profile Views:
class AthleteProfileDetailView(DetailView):
    model = AthleteProfile
    template_name = 'profiles/public/profile_details.html'
    context_object_name = 'profile'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['edit_url_name'] = 'athlete-edit'
        context['delete_url_name'] = 'athlete-delete'
        context['is_coach'] = False
        context['is_owner'] = (self.request.user.is_authenticated and self.request.user.pk ==self.object.user_id)
        return context

class AthleteProfileListView(ListView):
    model = AthleteProfile
    template_name = 'profiles/public/profile_list.html'
    context_object_name = 'profiles'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Our Athletes'
        context['page_description'] = 'Meet our athletes.'
        context['detail_url_name'] = 'athlete-details'

        return context

class AthleteProfileCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = AthleteProfile
    form_class = AthleteProfileForm
    template_name = 'profiles/dashboards/athlete/athlete_form.html'
    success_url = reverse_lazy('athletes-list')

    def test_func(self):
        return (
            self.request.user.groups.filter(name='Athlete').exists()
            and not hasattr(self.request.user, 'athlete_profile')
        )

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.save()
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_coach'] = False
        return context


class AthleteProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = AthleteProfile
    form_class = AthleteProfileForm
    context_object_name = 'athlete'
    template_name = 'profiles/dashboards/athlete/athlete_form.html'

    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)
    def get_success_url(self):
        return reverse_lazy('athlete-profile-dashboard')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_coach'] = False
        return context

class AthleteProfileDeleteView(LoginRequiredMixin, DeleteView):
    model = AthleteProfile
    template_name = 'shared/confirm_delete.html'
    success_url = reverse_lazy('athletes-list')
    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url_name'] = 'athlete-details'
        context['is_coach'] = False
        return context

# Coach Profile Views:
class CoachProfileListView(ListView):
    model = CoachProfile
    template_name = 'profiles/public/profile_list.html'
    context_object_name = 'profiles'

    def get_context_data(self, *, object_list=..., **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Our Coaches'
        context['page_description'] = 'Meet our coaches.'
        context['detail_url_name'] = 'coach-details'
        return context

class CoachProfileDetailView(DetailView):
    model = CoachProfile
    template_name = 'profiles/public/profile_details.html'
    context_object_name = 'profile'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['edit_url_name'] = 'coach-edit'
        context['delete_url_name'] = 'coach-delete'
        context['is_coach'] = True
        context['is_owner'] = (self.request.user.is_authenticated and self.request.user.pk == self.object.user_id)
        return context

class CoachProfileCreateView( LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = CoachProfile
    form_class = CoachProfileForm
    template_name = 'profiles/dashboards/coach/coach_form.html'
    success_url = reverse_lazy('coaches-list')
    def test_func(self):
        return (
            self.request.user.groups.filter(name='Coach').exists()
            and not hasattr(self.request.user, 'coach_profile')
        )

    def form_valid(self, form):
        form.instance.user = self.request.user
        form.instance.save()
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_coach'] = True
        return context

class CoachProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = CoachProfile
    context_object_name = 'coach'
    form_class = CoachProfileForm
    template_name = 'profiles/dashboards/coach/coach_form.html'
    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)
    def get_success_url(self):
        return reverse_lazy('coach-profile-dashboard')
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_coach'] = True
        return context

class CoachProfileDeleteView(LoginRequiredMixin, DeleteView):
    model = CoachProfile
    template_name = 'shared/confirm_delete.html'
    success_url = reverse_lazy('coaches-list')
    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cancel_url_name'] = 'coach-details'
        context['is_coach'] = True
        return context

def register_view(request):
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            role = form.cleaned_data['role']
            user = form.save()
            group, created = Group.objects.get_or_create(name=role.capitalize())
            user.groups.add(group)
            login(request, user)
            return redirect('complete-profile')
    else:
        form = RegistrationForm()

    return render(
        request,
        'registration/register.html',
          {'form': form, 'submit_label': 'Create Account'}
    )

# Register/Login Views:
@login_required
def complete_profile_view(request):
    submit_label = 'Complete Profile'
    has_coach_profile = hasattr(request.user, 'coach_profile')
    has_athlete_profile = hasattr(request.user, 'athlete_profile')

    if not has_athlete_profile and not has_coach_profile:
        form_class = AddRoleForm
        submit_label = 'Add Role'
        redirect_url_name = None
    elif not has_coach_profile:
        form_class = CoachProfileForm
        submit_label = 'Add Coach'
        redirect_url_name = 'coach-profile-dashboard'
    elif not has_athlete_profile:
        form_class = AthleteProfileForm
        submit_label = 'Add Athlete'
        redirect_url_name = 'athlete-profile-dashboard'
    else:
        return redirect('home')

    if request.method == 'POST':
        form = form_class(request.POST, request.FILES)
        if form.is_valid():
            if form_class == AddRoleForm:
                role = form.cleaned_data['role']
                group, created = Group.objects.get_or_create(name=role)
                request.user.groups.add(group)
                return redirect('complete-profile')
            profile = form.save(commit=False)
            profile.user = request.user
            profile.save()
            group_name = (
                'Coach' if form_class == CoachProfileForm else 'Athlete'
            )
            group, created = Group.objects.get_or_create(name=group_name)
            return redirect(redirect_url_name, pk=profile.pk)
    else:
        form = form_class()

    return render(
        request,
        'profiles/public/profile_form.html',
        {'form': form, 'submit_label': submit_label, }
    )

@login_required
def add_role_view(request):
    if request.method == 'POST':
        form = AddRoleForm(request.POST)

        if form.is_valid():
            role = form.cleaned_data['role']

            group, created = Group.objects.get_or_create(name=role)
            request.user.groups.add(group)
            return redirect('complete-profile')

    else:
        form = AddRoleForm(user = request.user)

    return render(
        request,
        'profiles/public/profile_form.html',
        {'form': form, 'submit_label': 'Add Role'}
    )

# Athlete Dashboard Views:
class AthleteDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'profiles/dashboards/athlete/athlete_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['athlete'] = self.request.user.athlete_profile
        return context


class AthleteTrainingsView(LoginRequiredMixin, TemplateView):
    template_name = 'profiles/dashboards/athlete/trainings/athlete_trainings.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['athlete'] = self.request.user.athlete_profile
        context['trainings'] = Training.objects.filter(athletes = self.request.user.athlete_profile)
        return context

class AthleteTrainingDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Training
    context_object_name = 'training'
    template_name = 'profiles/dashboards/athlete/trainings/athlete_training_detail.html'
    def get_queryset(self):
        return Training.objects.filter(athletes=self.request.user.athlete_profile)
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Athlete').exists()
                and hasattr(self.request.user, 'athlete_profile')
        )
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reflection'] = AthleteReflection.objects.filter(training=self.object, author = self.request.user.athlete_profile).first()
        return context

class AthleteCompetitionsView(LoginRequiredMixin, TemplateView):
    template_name = 'profiles/dashboards/athlete/competitions/athlete_competitions.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['athlete'] = self.request.user.athlete_profile
        context['competitions'] = Competition.objects.filter(athletes = self.request.user.athlete_profile)
        return context

class AthleteCompetitionDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Competition
    context_object_name = 'competition'
    template_name = 'profiles/dashboards/athlete/competitions/athlete_competition_detail.html'
    def get_queryset(self):
        return Competition.objects.filter(athletes=self.request.user.athlete_profile)
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Athlete').exists()
                and hasattr(self.request.user, 'athlete_profile')
        )
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['reflection'] = AthleteReflection.objects.filter(competition=self.object, author = self.request.user.athlete_profile).first()
        return context

class AthleteCoachesView(LoginRequiredMixin, TemplateView):
    template_name = 'profiles/dashboards/athlete/coaches/athlete_coaches.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['athlete'] = self.request.user.athlete_profile
        context['coaches'] = self.request.user.athlete_profile.coaches.all()
        return context




class AthleteAssignmentsView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Assignment
    context_object_name = 'assignments'
    template_name = 'profiles/dashboards/athlete/assignments/athlete_assignments.html'
    def get_queryset(self):
        completed_records = AssignmentCompletion.objects.filter(assignment=OuterRef('pk'), athlete=self.request.user.athlete_profile, completed=True)
        return Assignment.objects.filter(athletes = self.request.user.athlete_profile).annotate(
            is_completed=Exists(completed_records)
        ).order_by('is_completed', '-created_at')
    def test_func(self):
        return (self.request.user.groups.filter(name='Athlete').exists() and hasattr(self.request.user, 'athlete_profile'))

class AthleteAssignmentsDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Assignment
    context_object_name = 'assignment'
    template_name = 'profiles/dashboards/athlete/assignments/athlete_assignments_details.html'

    def get_queryset(self):
        return Assignment.objects.filter(athletes=self.request.user.athlete_profile)

    def test_func(self):
        return (
                self.request.user.groups.filter(name='Athlete').exists()
                and hasattr(self.request.user, 'athlete_profile')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        completed = AssignmentCompletion.objects.filter(athlete=self.request.user.athlete_profile, assignment=self.object).first()

        context['completion_record'] = completed
        return context

    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        action = request.POST.get('action')
        if action == 'complete':
            complete, created = AssignmentCompletion.objects.get_or_create(
                athlete=self.request.user.athlete_profile,
                assignment=self.object,

            )
            complete.completed = True
            complete.save(update_fields=['completed'])

        return redirect('athlete-assignment-details', pk=self.object.pk)


# Coach Dashboard Views:
class CoachDashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'profiles/dashboards/coach/coach_dashboard.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['coach'] = self.request.user.coach_profile
        return context

class CoachTrainingsView(LoginRequiredMixin, TemplateView):
    template_name = 'profiles/dashboards/coach/trainings/coach_trainings.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['coach'] = self.request.user.coach_profile
        context['trainings'] = Training.objects.filter(coaches=self.request.user.coach_profile)
        return context

class CoachTrainingDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    template_name = 'profiles/dashboards/coach/trainings/coach_training_detail.html'
    model = Training
    context_object_name = 'training'
    def get_queryset(self):
        return Training.objects.filter(coaches=self.request.user.coach_profile)
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['athletes'] = self.object.athletes.all()
        context['reflections'] = AthleteReflection.objects.filter(training=self.object, author__in=self.object.athletes.all()).select_related('author').order_by('-created_at')
        attendance_data = []
        for athlete in context['athletes']:
            attendance = TrainingAttendance.objects.filter(athlete=athlete, training=self.object).first()

            attendance_data.append({
                'athlete': athlete,
                'attendance': attendance,
            })
        context['attendance_data'] = attendance_data
        return context
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        action = request.POST.get('action')
        if action == 'attendance':
            athlete_ids = request.POST.getlist('athletes')
            for athlete in self.object.athletes.all():
                attendance, created = TrainingAttendance.objects.get_or_create(
                    athlete=athlete,
                    training=self.object,

                )
                attendance.attended = str(athlete.pk) in athlete_ids
                attendance.save()
        if action == 'complete':
            if self.object.start > timezone.now():
                messages.error(request, 'You cannot complete a training before it started!')
            else:
                self.object.is_completed = True
                self.object.save()
                messages.success(request, 'Training Completed!')
        return redirect ('coach-training-details', pk=self.object.pk)

class CoachTrainingsCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    form_class = TrainingForm
    context_object_name = 'training'
    template_name = 'profiles/dashboards/coach/trainings/coach_training_form.html'
    success_url = reverse_lazy('coach-dashboard-trainings')
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )
    def form_valid(self, form):
        response = super().form_valid(form)
        self.object.coaches.add(self.request.user.coach_profile)
        return response

class CoachTrainingsUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    form_class = TrainingForm
    context_object_name = 'training'
    template_name = 'profiles/dashboards/coach/trainings/coach_training_form.html'

    def get_success_url(self):
        if self.object.coaches.filter(pk=self.request.user.coach_profile.pk).exists():
            return reverse('coach-training-details', kwargs={'pk':self.object.pk})
        return reverse('coach-dashboard-trainings')
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )
    def get_queryset(self):
        return Training.objects.filter(coaches=self.request.user.coach_profile)

class CoachTrainingsDeleteView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Training
    context_object_name = 'training'
    template_name = 'profiles/dashboards/coach/trainings/coach_training_form.html'
    def get_queryset(self):
        return Training.objects.filter(coaches=self.request.user.coach_profile)
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form']= TrainingDeleteForm(instance=self.object)
        context['is_delete']=True
        context['cancel_url_name']='coach-training-details'
        context['object'] = self.object
        base_url = reverse('confirm-delete', kwargs={'pk':self.object.pk})
        params = urlencode({
            'model':'training',
            'cancel_url_name':'coach-training-details',
            'success_url_name':'coach-dashboard-trainings',
        })
        context['confirm_url'] = base_url + '?' + params
        return context

class CoachCompetitionsView(LoginRequiredMixin, TemplateView):
    template_name = 'profiles/dashboards/coach/competitions/coach_competitions.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['coach'] = self.request.user.coach_profile
        context['competitions'] = Competition.objects.filter(coaches = self.request.user.coach_profile)
        return context

class CoachCompetitionDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    template_name = 'profiles/dashboards/coach/competitions/coach_competition_detail.html'
    model = Competition
    context_object_name = 'competition'
    def get_queryset(self):
        return Competition.objects.filter(coaches=self.request.user.coach_profile)
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['athletes'] = self.object.athletes.all()
        context['reflections'] = AthleteReflection.objects.filter(competition=self.object, author__in=self.object.athletes.all()).select_related('author').order_by('-created_at')
        return context

class CoachCompetitionsCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    form_class = CompetitionForm
    context_object_name = 'competition'
    template_name = 'profiles/dashboards/coach/competitions/coach_competition_form.html'
    success_url = reverse_lazy('coach-dashboard-competitions')
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )
    def form_valid(self, form):
        response = super().form_valid(form)
        self.object.coaches.add(self.request.user.coach_profile)
        return response

class CoachCompetitionUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    form_class = CompetitionForm
    context_object_name = 'competition'
    template_name = 'profiles/dashboards/coach/competitions/coach_competition_form.html'

    def get_success_url(self):
        if self.object.coaches.filter(pk=self.request.user.coach_profile.pk).exists():
            return reverse('coach-competition-details', kwargs={'pk':self.object.pk})
        return reverse('coach-dashboard-competitions')
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )
    def get_queryset(self):
        return Competition.objects.filter(coaches=self.request.user.coach_profile)

class CoachCompetitionDeleteView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Competition
    context_object_name = 'competition'
    template_name = 'profiles/dashboards/coach/competitions/coach_competition_form.html'
    def get_queryset(self):
        return Competition.objects.filter(coaches=self.request.user.coach_profile)
    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form']= CompetitionDeleteForm(instance=self.object)
        context['is_delete']=True
        context['cancel_url_name']='coach-competition-details'
        context['object'] = self.object
        base_url = reverse('confirm-delete', kwargs={'pk':self.object.pk})
        params = urlencode({
            'model':'competition',
            'cancel_url_name':'coach-competition-details',
            'success_url_name':'coach-dashboard-competitions',
        })
        context['confirm_url'] = base_url + '?' + params
        return context

class CoachAthletesView(LoginRequiredMixin,UserPassesTestMixin, TemplateView):
    template_name = 'profiles/dashboards/coach/athletes/coach_athletes.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['coach'] = self.request.user.coach_profile
        context['athletes'] = self.request.user.coach_profile.athletes.all()
        return context
    def test_func(self):
        return (self.request.user.groups.filter(name='Coach').exists()
        and hasattr(self.request.user, 'coach_profile'))

class CoachAddAthletesView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'profiles/dashboards/coach/athletes/coach_add_athletes.html'
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['athletes']= AthleteProfile.objects.all().exclude(id__in=self.request.user.coach_profile.athletes.values_list('id', flat=True))
        context['coach'] = self.request.user.coach_profile
        return context
    def test_func(self):
        return (self.request.user.groups.filter(name='Coach').exists()
        and hasattr(self.request.user, 'coach_profile'))
    def post(self, request, *args, **kwargs):
        coach = request.user.coach_profile
        athlete_id = request.POST.get('athlete_id')
        action = request.POST.get('action')
        if action == 'assign':
            athlete = get_object_or_404(
                AthleteProfile.objects.exclude(id__in=coach.athletes.values_list('id', flat=True)), pk=athlete_id)
            coach.athletes.add(athlete)
        else:
            return HttpResponseBadRequest()
        return redirect('coach-athletes-add-dashboard')



class CoachRemoveAthletesView(LoginRequiredMixin, UserPassesTestMixin, View):

    def test_func(self):
            return (self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile'))
    def post(self, request, *args, **kwargs):
        coach = request.user.coach_profile
        athlete_id = request.POST.get('athlete_id')
        action = request.POST.get('action')
        if action == 'remove':
            athlete = get_object_or_404(
                coach.athletes.all(), pk=athlete_id)
            coach.athletes.remove(athlete)
        else:
            return HttpResponseBadRequest()
        return redirect('coach-athletes-dashboard')

class CoachAssignmentsView(LoginRequiredMixin, UserPassesTestMixin, ListView):
    model = Assignment
    context_object_name = 'assignments'
    template_name = 'profiles/dashboards/coach/assignments/coach_assignments.html'
    def get_queryset(self):
        return (Assignment.objects.filter(
            coach = self.request.user.coach_profile
        ).annotate(
            completed_count=Count(
                'assignmentcompletion__athlete',
                filter=Q(
                    assignmentcompletion__completed=True
                ),
                distinct=True
            ),
            athlete_count=Count('athletes', distinct=True),
        ).annotate(
            is_fully_completed=Case(
                When(
                    athlete_count__gt=0,
                    athlete_count=F('completed_count'),
                    then=Value(1)
                ),
                default=Value(0),
                output_field=IntegerField()
            )
        ).order_by(
            'is_fully_completed',
            '-created_at'
        ))
    def test_func(self):
        return (self.request.user.groups.filter(name='Coach').exists() and hasattr(self.request.user, 'coach_profile'))

class CoachAssignmentsCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    form_class = AssignmentForm
    context_object_name = 'assignment'
    template_name = 'profiles/dashboards/coach/assignments/coach_assignments_form.html'
    success_url = reverse_lazy('coach-dashboard-assignments')

    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )

    def form_valid(self, form):
        form.instance.coach = self.request.user.coach_profile
        response = super().form_valid(form)
        for athlete in self.object.athletes.all():
            completed, created = AssignmentCompletion.objects.get_or_create(
                athlete=athlete,
                assignment=self.object,

            )
        return response

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['coach'] = self.request.user.coach_profile
        return kwargs

class CoachAssignmentsDetailView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Assignment
    context_object_name = 'assignment'
    template_name = 'profiles/dashboards/coach/assignments/coach_assignments_details.html'

    def get_queryset(self):
        return Assignment.objects.filter(coach=self.request.user.coach_profile)

    def test_func(self):
        return (
                self.request.user.groups.filter(name='Coach').exists()
                and hasattr(self.request.user, 'coach_profile')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        completed_data = []
        for athlete in self.object.athletes.all():
            completed_record = AssignmentCompletion.objects.filter(athlete=athlete, assignment=self.object).first()

            completed = completed_record.completed if completed_record else False
            completed_data.append({
                'athlete': athlete,
                'completed': completed,
            })
        context['completed_data'] = completed_data
        return context

