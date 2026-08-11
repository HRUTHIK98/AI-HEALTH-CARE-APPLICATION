from django.test import TestCase
from django.urls import reverse


class PrescriptionChatUrlsTest(TestCase):

    def test_prescription_question_url_exists(self):
        url = reverse('prescription_question', args=[1])
        self.assertEqual(url, '/prescription-chat/question/1/')
