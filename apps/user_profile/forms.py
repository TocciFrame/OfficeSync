from django import forms

from .models import FacultyProfile, StudentProfile


class _BaseProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=150, required=True)
    last_name = forms.CharField(max_length=150, required=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].required = True
        if self.instance and self.instance.pk:
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name

    def save(self, commit=True):
        profile = super().save(commit=commit)
        if commit:
            user = profile.user
            user.first_name = self.cleaned_data['first_name']
            user.last_name = self.cleaned_data['last_name']
            user.save()
        return profile


class StudentProfileForm(_BaseProfileForm):
    class Meta:
        model = StudentProfile
        fields = ['department']


class FacultyProfileForm(_BaseProfileForm):
    class Meta:
        model = FacultyProfile
        fields = ['department', 'office_hours']
        widgets = {
            'office_hours': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Mon/Wed 2:00-4:00 PM, Thu 10:00 AM-12:00 PM, or by appointment',
            }),
        }