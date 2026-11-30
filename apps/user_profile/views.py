from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import FacultyProfileForm, StudentProfileForm
from .models import DEPARTMENT_CHOICES


@login_required
def profile_view(request):
    user = request.user
    faculty_profile = getattr(user, 'faculty_profile', None)
    student_profile = getattr(user, 'student_profile', None)

    is_faculty = faculty_profile is not None and student_profile is None
    profile = faculty_profile if is_faculty else student_profile

    form = None
    if profile is not None:
        form_class = FacultyProfileForm if is_faculty else StudentProfileForm
        if request.method == 'POST':
            form = form_class(request.POST, instance=profile)
            if form.is_valid():
                form.save()
                messages.success(request, "Profile updated successfully!")
                return redirect('user_profile:profile')
        else:
            form = form_class(instance=profile)

    return render(request, 'user_profile/profile.html', {
        'is_faculty': is_faculty,
        'profile': profile,
        'form': form,
        'department_choices': DEPARTMENT_CHOICES,
    })