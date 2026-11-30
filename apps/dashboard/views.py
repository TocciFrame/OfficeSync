from datetime import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Subquery
from django.http import HttpResponseForbidden
from django.shortcuts import redirect, render

from apps.user_profile.models import DEPARTMENT_CHOICES, FacultyProfile, StudentProfile
from .models import FacultyStatus


def format_back_at_time(raw_time):
    if not raw_time:
        return ''
    raw_time = raw_time.strip()
    for fmt in ('%H:%M', '%H:%M:%S', '%I:%M %p', '%I:%M%p'):
        try:
            dt = datetime.strptime(raw_time, fmt)
            return dt.strftime('%I:%M %p').lstrip('0')
        except ValueError:
            continue
    return raw_time[:50]


def to_24h_time(display_time):
    if not display_time:
        return ''
    display_time = display_time.strip()
    for fmt in ('%I:%M %p', '%I:%M%p', '%H:%M', '%H:%M:%S'):
        try:
            dt = datetime.strptime(display_time, fmt)
            return dt.strftime('%H:%M')
        except ValueError:
            continue
    return ''


@login_required
def dashboard_view(request):
    # Role: Faculty get the Status Manager; everyone else gets the Board View only.
    faculty_profile = FacultyProfile.objects.filter(user=request.user).first()
    is_faculty = (
        faculty_profile is not None
        and not StudentProfile.objects.filter(user=request.user).exists()
    )

    my_status = None

    # Make sure every registered faculty member has a status row (single query).
    missing = FacultyProfile.objects.filter(status_record__isnull=True)
    FacultyStatus.objects.bulk_create([
        FacultyStatus(faculty=fp, room_number=fp.office_room or '', status='OUT')
        for fp in missing
    ])

    # Status updates are Faculty (Admin) only.
    if request.method == 'POST':
        if not is_faculty:
            return HttpResponseForbidden("Only faculty can update their availability status.")

        my_status = FacultyStatus.objects.get(faculty=faculty_profile)
        valid_statuses = dict(FacultyStatus.STATUS_CHOICES)

        new_status = request.POST.get('status')
        new_room = request.POST.get('room_number')
        new_back_at = request.POST.get('back_at')

        if new_status in valid_statuses:
            my_status.status = new_status
            # Being back in the office makes an old "Back at" note meaningless.
            if new_status == 'IN_OFFICE' and new_back_at is None:
                my_status.back_at = ''
        if new_room is not None:
            my_status.room_number = new_room.strip()[:50]
        if new_back_at is not None:
            my_status.back_at = format_back_at_time(new_back_at)

        my_status.save()
        messages.success(request, "Your status has been updated.")
        return redirect('dashboard:dashboard')

    if is_faculty:
        my_status = FacultyStatus.objects.get(faculty=faculty_profile)

    # Search by professor name or department (code or full name).
    query = request.GET.get('q', '').strip()

    # Join: pull faculty + user in a single query
    faculty_list = FacultyStatus.objects.select_related('faculty__user', 'faculty').all()

    if query:
        # Departments are stored as codes (e.g. "CCS"), so also match the query
        # against the full names ("College of Computer Studies").
        matching_codes = [
            code for code, label in DEPARTMENT_CHOICES
            if query.lower() in label.lower()
        ]
        faculty_list = faculty_list.filter(
            Q(faculty__user__first_name__icontains=query) |
            Q(faculty__user__last_name__icontains=query) |
            Q(faculty__user__username__icontains=query) |
            Q(faculty__department__icontains=query) |
            Q(faculty__department__in=matching_codes)
        )

    faculty_list = faculty_list.order_by('faculty__user__last_name', 'faculty__user__first_name')

    # Subquery to get faculty IDs with status 'IN_OFFICE'
    # Inner query
    in_office_ids = FacultyStatus.objects.filter(status='IN_OFFICE').values('faculty_id')
    # Outer query
    available_now = FacultyProfile.objects.select_related('user').filter(
        id__in=Subquery(in_office_ids)
    ).order_by('user__last_name', 'user__first_name')

    status_options = [
        {'value': value, 'label': label, 'icon': FacultyStatus.STATUS_ICONS[value]}
        for value, label in FacultyStatus.STATUS_CHOICES
    ]

    context = {
        'available_now': available_now,
        'is_faculty': is_faculty,
        'my_status': my_status,
        'back_at_24h': to_24h_time(my_status.back_at) if my_status else '',
        'faculty_profile': faculty_profile,
        'faculty_list': faculty_list,
        'status_options': status_options,
        'query': query,
    }

    return render(request, 'dashboard/home.html', context)