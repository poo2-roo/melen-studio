from django.conf import settings
from django.core.files.storage import FileSystemStorage, storages

def avatar_storage():
    if settings.R2_BUCKET_NAME:
        return storages["releases"]
    return FileSystemStorage(location=settings.BASE_DIR / "public_media", base_url="/media/")
