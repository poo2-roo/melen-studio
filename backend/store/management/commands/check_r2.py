from botocore.exceptions import BotoCoreError, ClientError
from django.conf import settings
from django.core.files.storage import storages
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Vérifie l’accès au bucket Cloudflare R2 configuré."

    def handle(self, *args, **options):
        if not settings.R2_BUCKET_NAME:
            raise CommandError("R2 n’est pas configuré. Renseignez les variables R2 dans le fichier .env.")

        try:
            storage = storages["releases"]
            storage.bucket.meta.client.head_bucket(Bucket=settings.R2_BUCKET_NAME)
        except (BotoCoreError, ClientError) as exc:
            error = getattr(exc, "response", {}).get("Error", {})
            code = error.get("Code", exc.__class__.__name__)
            raise CommandError(
                f"Connexion à R2 impossible (code {code}). Vérifiez le bucket, l’Account ID et les clés API."
            ) from exc

        self.stdout.write(self.style.SUCCESS(f"Connexion R2 réussie pour le bucket « {settings.R2_BUCKET_NAME} »."))
