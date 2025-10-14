import os
import openai
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from django.conf import settings

openai.api_key = settings.OPENAI_API_KEY

class ChatView(GenericAPIView):
    """
    A rate-limited endpoint that safely proxies user messages to ChatGPT.
    Prevents abuse by enforcing rate limits and input size checks.
    """
    permission_classes = [AllowAny]

    @method_decorator(ratelimit(key='ip', rate='5/m', block=True))
    def post(self, request, *args, **kwargs):
        user_message = request.data.get("message", "").strip()
        if not user_message:
            return Response(
                {"error": "Missing or empty 'message' field."},
                status=status.HTTP_400_BAD_REQUEST
            )
        if len(user_message) > 1000:
            return Response(
                {"error": "Message too long. Limit to 1000 characters."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            response = openai.ChatCompletion.create(
                model="gpt-4o-mini",  # change once rag is implemented
                messages=[
                    {"role": "system", "content": "You are a helpful AI assistant."},
                    {"role": "user", "content": user_message},
                ],
                max_tokens=300,
                temperature=0.7,
            )
            reply = response["choices"][0]["message"]["content"]
            return Response({"reply": reply}, status=status.HTTP_200_OK)

        except openai.error.AuthenticationError:
            return Response(
                {"error": "Invalid API key."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except openai.error.RateLimitError:
            return Response(
                {"error": "OpenAI API rate limit reached. Try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        except Exception as e:
            return Response(
                {"error": f"Internal server error."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    # Optional GET route for quick testing
    @method_decorator(ratelimit(key='ip', rate='5/m', block=True))
    def get(self, request, *args, **kwargs):
        return Response(
            {"message": "ChatGPT endpoint is live! Send a POST with {'message': 'your text'}"},
            status=status.HTTP_200_OK
        )
