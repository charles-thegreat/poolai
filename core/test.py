from unittest.mock import patch
from django.test import override_settings
from django.urls import reverse, NoReverseMatch
from rest_framework.test import APITestCase
from rest_framework import status
import openai

@override_settings(RATELIMIT_ENABLE=False)  # disable django-ratelimit during tests
class ChatViewTests(APITestCase):
    def setUp(self):
        # Prefer reverse if the route is named "chat"; fall back to a common path.
        try:
            self.url = reverse("chat")
        except NoReverseMatch:
            self.url = "/api/chat/"

    def test_get_healthcheck_ok(self):
        resp = self.client.get(self.url)
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertIn("endpoint is live", resp.data.get("message", "").lower())

    @patch("openai.ChatCompletion.create")
    def test_post_success_returns_reply_and_calls_openai(self, mock_create):
        # Arrange
        mock_create.return_value = {
            "choices": [{"message": {"content": "Hello from ChatGPT"}}]
        }
        payload = {"message": "Hi there"}

        # Act
        resp = self.client.post(self.url, payload, format="json")

        # Assert response
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.assertEqual(resp.data, {"reply": "Hello from ChatGPT"})

        # Assert OpenAI called with expected params
        mock_create.assert_called_once()
        kwargs = mock_create.call_args.kwargs
        self.assertEqual(kwargs["model"], "gpt-4o-mini")
        self.assertEqual(kwargs["max_tokens"], 300)
        self.assertEqual(kwargs["temperature"], 0.7)

        # messages structure
        self.assertEqual(len(kwargs["messages"]), 2)
        self.assertEqual(kwargs["messages"][0]["role"], "system")
        self.assertEqual(kwargs["messages"][1]["role"], "user")
        self.assertEqual(kwargs["messages"][1]["content"], "Hi there")

    @patch("openai.ChatCompletion.create")
    def test_post_strips_input(self, mock_create):
        mock_create.return_value = {
            "choices": [{"message": {"content": "Trimmed OK"}}]
        }
        resp = self.client.post(self.url, {"message": "   hello   "}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

        # Ensure the trimmed version was sent upstream
        sent = mock_create.call_args.kwargs["messages"][1]["content"]
        self.assertEqual(sent, "hello")

    @patch("openai.ChatCompletion.create")
    def test_missing_message_400(self, mock_create):
        resp = self.client.post(self.url, {}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Missing or empty", resp.data["error"])
        mock_create.assert_not_called()

    @patch("openai.ChatCompletion.create")
    def test_too_long_message_400(self, mock_create):
        resp = self.client.post(self.url, {"message": "x" * 1001}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Message too long", resp.data["error"])
        mock_create.assert_not_called()

    @patch("openai.ChatCompletion.create")
    def test_openai_auth_error_500(self, mock_create):
        # Raise the real OpenAI AuthenticationError so the view's except block matches
        mock_create.side_effect = openai.error.AuthenticationError("bad key", None)

        resp = self.client.post(self.url, {"message": "test"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertIn("Invalid API key", resp.data["error"])

    @patch("openai.ChatCompletion.create")
    def test_openai_rate_limit_429(self, mock_create):
        mock_create.side_effect = openai.error.RateLimitError("rate limited", None)

        resp = self.client.post(self.url, {"message": "test"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_429_TOO_MANY_REQUESTS)
        self.assertIn("rate limit", resp.data["error"].lower())

    @patch("openai.ChatCompletion.create")
    def test_openai_generic_error_500(self, mock_create):
        mock_create.side_effect = Exception("boom")

        resp = self.client.post(self.url, {"message": "test"}, format="json")
        self.assertEqual(resp.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertIn("Internal server error", resp.data["error"])
