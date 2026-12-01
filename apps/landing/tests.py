from django.test import TestCase
from django.urls import reverse


class LandingTests(TestCase):
    def test_landing_page_loads_and_does_not_claim_tracking(self):
        resp = self.client.get(reverse('landing:index'))
        self.assertEqual(resp.status_code, 200)
        self.assertNotContains(resp, 'Tracking')