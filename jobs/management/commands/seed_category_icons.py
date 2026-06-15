import os
from django.core.management.base import BaseCommand
from jobs.models import Category
from django.conf import settings
from django.core.files.base import ContentFile


class Command(BaseCommand):
    help = "Creates SVG placeholder icons for categories"

    def handle(self, *args, **options):
        category_icons = {
            "it": ("İT", "#3b82f6"),
            "marketing": ("Marketinq", "#a855f7"),
            "sales": ("Satış", "#22c55e"),
            "hr": ("HR", "#f97316"),
            "design": ("Dizayn", "#ec4899"),
            "finance": ("Maliyyə", "#eab308"),
            "education": ("Təhsil", "#6366f1"),
            "healthcare": ("Səhiyyə", "#ef4444"),
        }

        media_root = settings.MEDIA_ROOT
        cat_dir = os.path.join(media_root, "categories")
        os.makedirs(cat_dir, exist_ok=True)

        for cat in Category.objects.all():
            if cat.slug not in category_icons:
                continue
            label, color = category_icons[cat.slug]

            svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120">
  <rect width="120" height="120" rx="24" fill="{color}" opacity="0.15"/>
  <rect x="12" y="12" width="96" height="96" rx="20" fill="{color}" opacity="0.25"/>
  <text x="60" y="65" font-family="system-ui, sans-serif" font-size="28" font-weight="bold" fill="{color}" text-anchor="middle">{label[0]}</text>
  <text x="60" y="95" font-family="system-ui, sans-serif" font-size="10" fill="{color}" text-anchor="middle" opacity="0.7">{label}</text>
</svg>'''

            filename = f"{cat.slug}.svg"
            filepath = os.path.join(cat_dir, filename)

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(svg)

            with open(filepath, "rb") as f:
                cat.image.save(filename, ContentFile(f.read()), save=True)

            self.stdout.write(self.style.SUCCESS(f"  [OK] {cat.name} -> {filename}"))

        count = Category.objects.filter(image__isnull=False).count()
        self.stdout.write(self.style.SUCCESS(f"Done! {count} categories have icons."))
