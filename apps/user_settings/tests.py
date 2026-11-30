from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.user_profile.models import StudentProfile

from .models import UserSettings

User = get_user_model()
URL = 'user_settings:settings'


class SettingsPageTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('stu', password='x')
        StudentProfile.objects.create(user=self.user, school_id='S-1', department='CCS')
        self.client.force_login(self.user)

    def test_settings_only_offers_display_and_logout(self):
        resp = self.client.get(reverse(URL))
        self.assertContains(resp, 'Enable Dark Mode')
        self.assertContains(resp, reverse('authentication:logout'))
        # No messaging / notification features (project scope: status board only)
        self.assertNotContains(resp, 'Email Notifications')
        self.assertNotContains(resp, 'Status Change Alerts')

    def test_default_is_light_mode(self):
        resp = self.client.get(reverse('dashboard:dashboard'))
        self.assertNotContains(resp, '<html lang="en" class="dark"')
        self.assertFalse(UserSettings.objects.filter(user=self.user, dark_mode=True).exists())

    def test_turning_dark_mode_on_is_saved_and_applied(self):
        resp = self.client.post(reverse(URL), {'dark_mode': 'true'})
        self.assertEqual(resp.json(), {'dark_mode': True})
        self.assertTrue(UserSettings.objects.get(user=self.user).dark_mode)
        self.assertContains(self.client.get(reverse('dashboard:dashboard')), 'class="dark"')

    def test_turning_dark_mode_off_is_saved(self):
        UserSettings.objects.create(user=self.user, dark_mode=True)
        self.client.post(reverse(URL), {'dark_mode': 'false'})
        self.assertFalse(UserSettings.objects.get(user=self.user).dark_mode)