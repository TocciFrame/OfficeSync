from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.user_profile.models import FacultyProfile, StudentProfile

User = get_user_model()


def register_payload(**overrides):
    data = {
        'role': 'student',
        'first_name': 'Ana',
        'last_name': 'Cruz',
        'username': 'anacruz',
        'email': 'ana.cruz@cit.edu',
        'school_id': '23-0001-001',
        'department': 'CCS',
        'password': 'password123',
        'confirm_password': 'password123',
    }
    data.update(overrides)
    return data


@override_settings(INSTITUTIONAL_EMAIL_DOMAINS=['cit.edu'])
class RegisterTests(TestCase):
    def test_non_institutional_email_is_rejected(self):
        resp = self.client.post(reverse('authentication:register'), register_payload(email='ana@gmail.com'))
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(User.objects.filter(username='anacruz').exists())
        self.assertIn('email', resp.context['form'].errors)

    def test_institutional_email_creates_student(self):
        resp = self.client.post(reverse('authentication:register'), register_payload())
        self.assertRedirects(resp, reverse('authentication:login'))
        self.assertTrue(StudentProfile.objects.filter(user__username='anacruz').exists())

    def test_faculty_role_creates_faculty_profile(self):
        self.client.post(reverse('authentication:register'), register_payload(role='faculty'))
        self.assertTrue(FacultyProfile.objects.filter(user__username='anacruz').exists())

    def test_new_user_gets_light_mode_in_database(self):
        self.client.post(reverse('authentication:register'), register_payload())
        settings_row = User.objects.get(username='anacruz').settings
        self.assertFalse(settings_row.dark_mode)

    @override_settings(INSTITUTIONAL_EMAIL_DOMAINS=[])
    def test_empty_domain_list_accepts_any_email(self):
        self.client.post(reverse('authentication:register'), register_payload(email='ana@gmail.com'))
        self.assertTrue(User.objects.filter(username='anacruz').exists())


class LogoutTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('u1', password='password123')
        StudentProfile.objects.create(user=self.user, school_id='23-0001-002', department='CCS')
        self.client.force_login(self.user)

    def test_logout_requires_post(self):
        self.assertEqual(self.client.get(reverse('authentication:logout')).status_code, 405)
        self.assertEqual(self.client.get(reverse('dashboard:dashboard')).status_code, 200)

    def test_post_logout_ends_session(self):
        self.client.post(reverse('authentication:logout'))
        resp = self.client.get(reverse('dashboard:dashboard'))
        self.assertEqual(resp.status_code, 302)