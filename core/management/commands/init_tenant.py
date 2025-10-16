from core.models import Client, Domain
from django.core.management.base import BaseCommand

class Command(BaseCommand):
    help = 'Create the public tenant and domain'

    def handle(self, *args, **kwargs):
        self.stdout.write("Creating public tenant and domain...")
        # create your public tenant
        tenant = Client(schema_name='public',
                        name='public',
                        paid_until='2025-01-01',
                        on_trial=False)
        tenant.save()

        # Add one or more domains for the tenant
        domain = Domain()
        domain.domain = 'localhost' # don't add your port or www here! on a local server you'll want to use localhost here
        domain.tenant = tenant
        domain.is_primary = True
        domain.save()