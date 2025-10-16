import os
import openai
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from django.conf import settings
from openai import OpenAI


openai.api_key = settings.OPENAI_API_KEY

def extract_output_text(data: dict) -> str:
    """Return the first output_text string from a Responses API payload.
    Falls back to legacy {reply: "..."} if present.
    """
    if isinstance(data, dict) and isinstance(data.get("reply"), str):
        return data["reply"]

    if isinstance(data, dict) and data.get("object") == "response":
        for item in data.get("output", []) or []:
            if item.get("type") == "message":
                for block in item.get("content", []) or []:
                    if block.get("type") == "output_text":
                        text = block.get("text")
                        if isinstance(text, str) and text.strip():
                            return text
    return "(No reply found)"


# views.py
from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from django.conf import settings
import openai
import json

class ChatView(GenericAPIView):
    permission_classes = [AllowAny]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # assumes you've created a client elsewhere; otherwise:

        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        # If you already have self.client, keep using that.
        assert hasattr(self, "client"), "self.client must be initialized"

    @method_decorator(ratelimit(key='ip', rate='5/m', block=True))
    def post(self, request, *args, **kwargs):
        user_message = (request.data.get("message") or "").strip()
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
            resp = self.client.responses.create(
                model="gpt-4o-mini",  # swap later when you wire RAG
                tools=[{
                    "type": "file_search",
                    "max_num_results": 20,
                    "vector_store_ids": ["vs_68f125fbc49081918c0b64114425e71c"],
                }],
                input=user_message,
            )

            # Coerce SDK object -> dict (supports multiple SDK versions)
            if hasattr(resp, "model_dump_json"):
                resp_dict = json.loads(resp.model_dump_json())
            elif hasattr(resp, "model_dump"):
                resp_dict = resp.model_dump()
            elif hasattr(resp, "to_dict"):
                resp_dict = resp.to_dict()
            else:
                # In many versions, the returned object is already dict-like
                resp_dict = dict(resp)

            reply_text = extract_output_text(resp_dict)
            return Response({"reply": reply_text}, status=status.HTTP_200_OK)

        except openai.AuthenticationError:
            return Response(
                {"error": "Invalid API key."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except openai.RateLimitError:
            return Response(
                {"error": "OpenAI API rate limit reached. Try again later."},
                status=status.HTTP_429_TOO_MANY_REQUESTS
            )
        except Exception:
            # avoid leaking internals; log server-side if needed
            return Response(
                {"error": "Internal server error."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


    # Optional GET route for quick testing
    @method_decorator(ratelimit(key='ip', rate='5/m', block=True))
    def get(self, request, *args, **kwargs):
        return Response(
            {"message": "ChatGPT endpoint is live! Send a POST with {'message': 'your text'}"},
            status=status.HTTP_200_OK
        )
