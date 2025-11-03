import os
import openai
from rest_framework.generics import GenericAPIView
from django.views import View
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from django.conf import settings
from openai import OpenAI
import json
from markdown import markdown


openai.api_key = settings.OPENAI_API_KEY

# utils/openai_extract.py
def extract_output_text_and_sources(data: dict):
    """
    Extracts the first assistant text and any file citation sources.
    Returns a tuple: (text, sources)
    where sources = list of {"filename": str, "file_id": str, "index": int}
    """
    text = "(No reply found)"
    sources = []

    # Legacy shape
    if isinstance(data, dict) and isinstance(data.get("reply"), str):
        return data["reply"], []

    if isinstance(data, dict) and data.get("object") == "response":
        for item in data.get("output", []) or []:
            if item.get("type") == "message":
                for block in item.get("content", []) or []:
                    if block.get("type") == "output_text":
                        if isinstance(block.get("text"), str):
                            text = block["text"].strip() or text
                        for ann in block.get("annotations", []) or []:
                            if ann.get("type") == "file_citation":
                                sources.append({
                                    "filename": ann.get("filename"),
                                    "file_id": ann.get("file_id"),
                                    "index": ann.get("index"),
                                })
        # Deduplicate by file_id + index
        unique = {}
        for s in sources:
            key = (s["file_id"], s["index"])
            if key not in unique:
                unique[key] = s
        sources = list(unique.values())

    return text, sources


class ChatView(GenericAPIView):
    permission_classes = [AllowAny]
    serializer_class = None  # No serializer; manual parsing
    conversation_id = None  

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        assert hasattr(self, "client"), "self.client must be initialized"

    @method_decorator(ratelimit(key='ip', rate='5/m', block=True))
    def post(self, request, *args, **kwargs):
        user_message = (request.data.get("message") or "").strip()
        previous_response_id = request.data.get("previous_response_id")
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
                model="gpt-4o-mini",  
                previous_response_id=previous_response_id,
                tools=[{
                    "type": "file_search",
                    "max_num_results": 20,
                    "vector_store_ids": ["vs_68f7ae9adfe88191af0d158edb2d3629"],
                }],
                input=user_message,
                instructions="You are a helpful assistant named Ops Sherpa that uses citations whenever necessary. " \
                "Do not mention that the user has provided files, because the files were provided without the user's involvement." \
                "Assume all questions are related to pool equipment and installation. Assume the user always wants you to refer to the files provided." \
                "Use direct quotations with quotation marks from the files to back up your answers whenever possible." \
                "Only use markdown formatting in your response." \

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

            reply_text, sources = extract_output_text_and_sources(resp_dict)
            reply_text = markdown(reply_text)
            return Response({"reply": reply_text, 
                             "sources":sources,
                             "response_id":resp.id}, status=status.HTTP_200_OK)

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
