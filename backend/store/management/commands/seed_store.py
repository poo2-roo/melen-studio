import os
from urllib.request import urlopen
import json
from django.core.management.base import BaseCommand
from store.models import Product
class Command(BaseCommand):
    def handle(self,*args,**kwargs):
        from pathlib import Path
        path = Path(__file__).resolve().parents[4] / "frontend" / "lib" / "catalog.json"
        for p in json.loads(path.read_text(encoding="utf-8-sig")):
            Product.objects.update_or_create(slug=p["id"],defaults={
                **{k:p[k] for k in ["title","kind","category","price","art","description","rating"]},"published":True})
        self.stdout.write("Catalogue initialisé.")
