from django.utils import timezone

from django import forms

from trainings.models import Training, TrainingType, TrainingAttendance


class TrainingForm(forms.ModelForm):
    class Meta:
        model = Training
        exclude = ['is_completed', 'reminder_sent']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Title'}),
            'start': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'finish': forms.TimeInput(attrs={'type': 'time'}),
            'location': forms.TextInput(attrs={'placeholder': 'Location'}),
            'description': forms.Textarea(attrs={'placeholder': 'Description'}),
            'types': forms.TextInput(attrs={'placeholder': 'Type of Training'}),
            'coaches': forms.CheckboxSelectMultiple(attrs={'class': 'form-control'}),
            'athletes': forms.CheckboxSelectMultiple(attrs={'class': 'form-control'}),
        }
        labels = {
            'title': 'Title',
            'start': 'Start Time',
            'finish': 'Finish Time',
            'location': 'Location',
            'description': 'Description',
            'types': 'Type of Training',
            'coaches': 'Coaches',
            'athletes': 'Athletes',
        }
        help_texts = {
            'description': 'Provide a detailed overview of the training.',
        }
        error_messages = {
            'title': {
                'required': 'Please, enter a title.',
            },
            'start': {
                'required': 'Please, enter a start time.',
            },
            'finish': {
                'required': 'Please, enter a finish time.',
            },
            'types': {
                'required': 'Please, enter a type of training.',
            },
            'coaches': {
                'required': 'Please, select coaches.',
            },
            'athletes': {
                'required': 'Please, select athletes.',
            },
            'location': {
                'required': 'Please enter a location.',
            },
        }

    def clean_start(self):
        start = self.cleaned_data.get('start')
        if not start:
            return start
        if not self.instance.pk:
            if start<timezone.now():
                raise forms.ValidationError('Start time must be in the future!')
        elif start !=self.instance.start:
            if start<timezone.now():
                raise forms.ValidationError('Start time must be in the future!')
        return start

    def clean(self):
        cleaned_data = super().clean()
        now = timezone.now()
        start = cleaned_data.get('start')
        finish = cleaned_data.get('finish')
        is_completed = cleaned_data.get('is_completed')
        if is_completed and start and start>now:
            raise forms.ValidationError('The training cannot be completed before it started! ')
        if start and finish and start.time() >= finish:
            raise forms.ValidationError('The finish time must be later than the start time!')
        return cleaned_data

    def __str__(self):
        return f"{self.title} - {self.start} : {self.finish}"

class TrainingTypeForm(forms.ModelForm):
    class Meta:
        model = TrainingType
        fields = '__all__'
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'Training Type'}),
        }
        labels = {
            'title': 'Type of Training',
        }
        help_texts = {
            'title': 'Enter a training type.',
        }
        error_messages = {
            'title': {
                'required': 'Please, enter a training type.',
                'unique': 'This training type already exists.',
            }
        }

class TrainingAttendanceForm(forms.ModelForm):
    class Meta:
        model = TrainingAttendance
        fields = ['attended']

class TrainingDeleteForm(forms.ModelForm):
    class Meta:
        model = Training
        exclude = ['is_completed', 'reminder_sent']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.disabled = True
