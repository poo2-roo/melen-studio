from django.core.files.storage import storages
from django.utils.text import get_valid_filename, slugify

def release_storage():
    return storages["releases"]

def release_path(instance, filename):
    product = slugify(instance.product.slug) or "product"
    version = slugify(instance.version.replace(".", "-")) or "version"
    return "/".join(("releases", product, instance.channel, instance.platform, version, get_valid_filename(filename)))
