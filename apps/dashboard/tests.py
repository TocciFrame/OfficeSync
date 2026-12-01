from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.user_profile.models import FacultyProfile, StudentProfile
from .models import FacultyStatus

User = get_user_model()
URL = 'dashboard:dashboard'


def make_faculty(username, dept='CCS', first='Maria', last='Santos', **extra):
    user = User.objects.create_user(username, password='password123', first_name=first, last_name=last)
    profile = FacultyProfile.objects.create(user=user, school_id=f'FAC-{username}', department=dept, **extra)
    return user, profile


def make_student(username='stu'):
    user = User.objects.create_user(username, password='password123')
    StudentProfile.objects.create(user=user, school_id=f'STU-{username}', department='CCS')
    return user


class BoardViewTests(TestCase):
    def test_login_required(self):
        self.assertEqual(self.client.get(reverse(URL)).status_code, 302)

    def test_student_sees_board_but_no_status_manager(self):
        make_faculty('prof1')
        self.client.force_login(make_student())
        resp = self.client.get(reverse(URL))
        self.assertContains(resp, 'Prof. Maria Santos')
        self.assertNotContains(resp, 'Status Manager')
        self.assertFalse(resp.context['is_faculty'])

    def test_board_shows_room_status_and_office_hours(self):
        user, fp = make_faculty('prof1', office_hours='Mon 2-4 PM')
        FacultyStatus.objects.update_or_create(faculty=fp, defaults={'status': 'IN_CLASS', 'room_number': 'Rm 204'})
        self.client.force_login(make_student())
        resp = self.client.get(reverse(URL))
        self.assertContains(resp, 'Rm 204')
        self.assertContains(resp, 'In-Class')
        self.assertContains(resp, 'Mon 2-4 PM')

    def test_status_rows_created_for_new_faculty(self):
        make_faculty('prof1')
        self.client.force_login(make_student())
        self.client.get(reverse(URL))
        self.assertEqual(FacultyStatus.objects.count(), 1)


class SearchTests(TestCase):
    def setUp(self):
        make_faculty('prof1', dept='CCS', first='Maria', last='Santos')
        make_faculty('prof2', dept='CEA', first='Jose', last='Reyes')
        self.client.force_login(make_student())

    def names(self, q):
        resp = self.client.get(reverse(URL), {'q': q})
        return [item.faculty.user.last_name for item in resp.context['faculty_list']]

    def test_search_by_name(self):
        self.assertEqual(self.names('santos'), ['Santos'])

    def test_search_by_department_code(self):
        self.assertEqual(self.names('CEA'), ['Reyes'])

    def test_search_by_full_department_name(self):
        self.assertEqual(self.names('Computer Studies'), ['Santos'])


class StatusToggleTests(TestCase):
    def setUp(self):
        self.user, self.fp = make_faculty('prof1')
        self.client.force_login(self.user)

    def status(self):
        return FacultyStatus.objects.get(faculty=self.fp)

    def test_faculty_sees_status_manager(self):
        self.assertContains(self.client.get(reverse(URL)), 'Status Manager')

    def test_one_click_status_change(self):
        self.client.post(reverse(URL), {'status': 'IN_CLASS'})
        self.assertEqual(self.status().status, 'IN_CLASS')

    def test_room_and_back_at_are_saved(self):
        self.client.post(reverse(URL), {'room_number': 'Rm 305', 'back_at': '14:30'})
        s = self.status()
        self.assertEqual(s.room_number, 'Rm 305')
        self.assertEqual(s.back_at, '2:30 PM')

    def test_invalid_status_is_ignored(self):
        self.client.post(reverse(URL), {'status': 'IN_CLASS'})
        self.client.post(reverse(URL), {'status': 'HACKED'})
        self.assertEqual(self.status().status, 'IN_CLASS')

    def test_back_in_office_clears_back_at_note(self):
        self.client.post(reverse(URL), {'status': 'ON_BREAK'})
        self.client.post(reverse(URL), {'back_at': '13:00'})
        self.client.post(reverse(URL), {'status': 'IN_OFFICE'})
        self.assertEqual(self.status().back_at, '')

    def test_student_cannot_change_status(self):
        self.client.force_login(make_student())
        resp = self.client.post(reverse(URL), {'status': 'IN_OFFICE'})
        self.assertEqual(resp.status_code, 403)
        self.assertEqual(self.status().status, 'OUT')