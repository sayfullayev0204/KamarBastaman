from django.core.management.base import BaseCommand
from django.utils.text import slugify
from app.models import Category, SubCategory

class Command(BaseCommand):
    help = "Barcha kategoriya va subkategoriyalarni yaratadi"

    def handle(self, *args, **options):
        data = {
            "Salomatlik xizmatlari": ["Hamshira xizmati", "Massaj xizmati", "Sport va Fitness", "Bemorlarni parvarishlash", "Shifokor maslahati"],
            "Ta’lim xizmatlari": ["Raqamli texnologiya", "Sun’iy intellekt", "Robototexnika", "Xorijiy til", "Xunarmandchilik"],
            "Ijtimoiy xizmatlar": ["Enaga xizmati", "Keksalarni parvarishlash", "Nogironlarni parvarishlash", "Bozorlik qilish", "Banya va sauna"],
            "Maishiy xizmatlar": ["Maishiy texnika ta’mirlash", "Elektrik", "Santexnik", "Gaz ustasi", "Mebel ta’mirlash"],
            "Uy xizmatlari": ["Kir yuvish", "Gilam yuvish", "Taom tayyorlash", "Uy tozalash", "Go‘zallik saloni"],
            "Qurilish xizmatlari": ["Beton qo‘yish", "G‘isht terish", "Tom yopish", "Shuvoq", "Svarka"],
            "Transport xizmatlari": ["Taksi", "Yetkazib berish", "Yuk tashish", "Avto ta’mirlash"],
            # qolganlarini ham qo'shishingiz mumkin
        }

        for cat_name, sub_names in data.items():
            cat_slug = slugify(cat_name)
            category, _ = Category.objects.get_or_create(slug=cat_slug, defaults={'name': cat_name})

            for sub_name in sub_names:
                sub_slug = slugify(f"{cat_name}-{sub_name}")
                SubCategory.objects.get_or_create(
                    slug=sub_slug,
                    defaults={'name': sub_name, 'category': category}
                )

        self.stdout.write(self.style.SUCCESS("✅ Barcha kategoriyalar va subkategoriyalar yaratildi!"))