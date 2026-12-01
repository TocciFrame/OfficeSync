from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import FacultyProfile, StudentProfile

User = get_user_model()
URL = 'user_profile:profile'


class ProfileTests(TestCase):
    def test_faculty_can_set_department_and_default_office_hours(self):
        user = User.objects.create_user('prof', password='x', first_name='Maria', last_name='Santos')
        FacultyProfile.objects.create(user=user, school_id='F-1', department='CCS')
        self.client.force_login(user)

        resp = self.client.post(reverse(URL), {
            'first_name': 'Maria', 'last_name': 'Santos',
            'department': 'CEA', 'office_hours': 'Mon/Wed 2-4 PM',
        })
        self.assertRedirects(resp, reverse(URL))
        fp = FacultyProfile.objects.get(user=user)
        self.assertEqual(fp.department, 'CEA')
        self.assertEqual(fp.office_hours, 'Mon/Wed 2-4 PM')

    def test_student_can_update_department_but_has_no_office_hours(self):
        user = User.objects.create_user('stu', password='x')
        StudentProfile.objects.create(user=user, school_id='S-1', department='CCS')
        self.client.force_login(user)

        page = self.client.get(reverse(URL))
        self.assertNotContains(page, 'Default Office Hours')

        self.client.post(reverse(URL), {'first_name': 'Ana', 'last_name': 'Cruz', 'department': 'CASE'})
        self.assertEqual(StudentProfile.objects.get(user=user).department, 'CASE')
        user.refresh_from_db()
        self.assertEqual(user.first_name, 'Ana')

    def test_department_is_required(self):
        user = User.objects.create_user('stu', password='x')
        StudentProfile.objects.create(user=user, school_id='S-1', department='CCS')
        self.client.force_login(user)
        resp = self.client.post(reverse(URL), {'first_name': 'Ana', 'last_name': 'Cruz', 'department': ''})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(StudentProfile.objects.get(user=user).department, 'CCS')