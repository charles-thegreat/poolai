from django.core.management.base import BaseCommand
import openai
import os
from django.conf import settings



class Command(BaseCommand):
    help = 'Bootstrap GPT RAG system (placeholder command)'

    def handle(self, *args, **kwargs):
        # scripts/bootstrap_rag.py  (run this once)
        openai.api_key = settings.OPENAI_API_KEY
        client = openai.OpenAI()

        # Create a vector store
        vs = client.vector_stores.create(name="pool-knowledge")
        # Upload files (PDFs, docs, etc.)
        corpus_dir = os.path.join(os.path.dirname(settings.BASE_DIR), "corpus/txt_conversions")
        file_paths = []
        if os.path.isdir(corpus_dir):
            for root, _, files in os.walk(corpus_dir):
                for fname in files:
                    file_paths.append(os.path.join(root, fname))
        file_streams = [open(p, "rb") for p in file_paths]
        client.vector_stores.file_batches.upload_and_poll(
            vector_store_id=vs.id,
            files=file_streams
        )
        print("VECTOR_STORE_ID:", vs.id)
        #vs_68f125fbc49081918c0b64114425e71c

        self.stdout.write(self.style.SUCCESS('GPT RAG system bootstrapped successfully (placeholder).'))