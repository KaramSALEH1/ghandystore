"""
Fill a local database with fake store data for manual testing.

    python manage.py seed_demo          # add demo data (safe to re-run)
    python manage.py seed_demo --reset  # delete previous demo data first

Refuses to run when DEBUG is off, so it can never touch production data.
"""
import io
import random

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from PIL import Image, ImageDraw

from item.models import Category, City, Item, ItemColor, ItemColorImage, ItemRequest, Place

DEMO_USERNAME = "demo"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin12345"

CITIES = {
    "دمشق": ["المزة", "المالكي", "باب توما", "كفرسوسة"],
    "حلب": ["الفرقان", "الجميلية", "حلب الجديدة"],
    "حمص": ["الإنشاءات", "الوعر"],
    "اللاذقية": ["الزراعة", "الشيخ ضاهر"],
}

# (category, name, price, description, sizes, colors[(name, hex, sold_out)], is_sold)
ITEMS = [
    ("حقائب", "حقيبة باتشورك نيلية", 110000, "حقيبة متينة من قطع قماش نيلية مُعاد تدويرها، ببطانة قطنية دافئة.", None,
     [("نيلي", "#3B4A6B", False), ("رملي", "#D8C3A5", False)], False),
    ("حقائب", "حقيبة كتف من الكتان", 105000, "حقيبة كتف خفيفة من الكتان الطبيعي، مناسبة للاستعمال اليومي.", None,
     [("عاجي", "#EFE6D2", False), ("زيتي", "#5E5E4B", False)], False),
    ("حقائب", "حقيبة سفر صغيرة", 135000, "حقيبة لعطلة نهاية الأسبوع بجيوب داخلية ومقابض جلدية.", None,
     [("طيني", "#A0674B", False), ("فحمي", "#3A3A3A", True)], False),
    ("حقائب", "حقيبة ظهر مطرّزة", 125000, "حقيبة ظهر بتطريز يدوي على الجيب الأمامي.", None,
     [("بيج", "#EBD6C3", False)], True),
    ("كلتش", "كلتش مطوي رملي", 78000, "كلتش بطيّة ناعمة ولمعة هادئة، للسهرات البسيطة.", None,
     [("رملي", "#D8C3A5", False), ("ذهبي", "#C79D4C", False)], False),
    ("كلتش", "كلتش ظرف كريمي", 72000, "كلتش على شكل ظرف بإغلاق مغناطيسي.", None,
     [("كريمي", "#F4EBDD", False), ("وردي باهت", "#D9A5A0", False)], False),
    ("كلتش", "كلتش منتصف الليل", 82000, "كلتش داكن بخيوط فضية دقيقة.", None,
     [("كحلي", "#1F2A44", False)], False),
    ("ألبسة", "قميص كتان", 95000, "قميص كتان واسع بأزرار خشبية.", ["S", "M", "L"],
     [("زيتي", "#5E5E4B", False), ("بيج", "#EBD6C3", False)], False),
    ("ألبسة", "جاكيت باتشورك", 185000, "جاكيت من قطع قماش متناسقة، كل قطعة فريدة.", ["M", "L", "XL"],
     [("نيلي", "#3B4A6B", False), ("طيني", "#A0674B", True)], False),
    ("ألبسة", "فستان قطني طويل", 160000, "فستان قطني مريح بقصّة واسعة وجيوب جانبية.", ["S", "M", "L", "XL"],
     [("عاجي", "#EFE6D2", False), ("زيتي", "#5E5E4B", False)], False),
    ("ألبسة", "كنزة صوف محبوكة", 140000, "كنزة صوف ثقيلة محبوكة يدوياً.", ["M", "L"],
     [("رمادي", "#8A8A80", False)], False),
    ("ألبسة", "شال مطبّع", 55000, "شال خفيف بطبعات مستوحاة من النقوش الشامية.", None,
     [("رملي", "#D8C3A5", False), ("خمري", "#7A2E3A", False)], False),
    ("هاندميد", "سلة مشغولة يدوياً", 65000, "سلة من القش مشغولة يدوياً، لتنظيم البيت.", None,
     [("طبيعي", "#C9A36B", False)], False),
    ("هاندميد", "محفظة كروشيه", 45000, "محفظة صغيرة بالكروشيه بخيوط قطنية.", None,
     [("زيتي", "#5E5E4B", False), ("بيج", "#EBD6C3", False), ("وردي", "#D9A5A0", False)], False),
    ("هاندميد", "حامل مفاتيح مطرّز", 15000, "حامل مفاتيح بتطريز يدوي، هدية لطيفة.", None,
     [("أحمر", "#A23B2C", False)], False),
    ("هاندميد", "دفتر بغلاف قماش", 30000, "دفتر بغلاف من قماش مُعاد تدويره وخياطة يدوية.", None,
     [("نيلي", "#3B4A6B", False)], True),
]


def _hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


SHAPES = {"ألبسة": "garment", "كلتش": "pouch", "حقائب": "bag"}


def _placeholder(hex_color, seed, shape="bag", size=(1200, 900)):
    """A simple product-like picture: soft backdrop and a shape in the product colour."""
    rnd = random.Random(seed)
    color = _hex_to_rgb(hex_color)
    backdrop = (247, 239, 230)
    img = Image.new("RGB", size, backdrop)
    draw = ImageDraw.Draw(img)
    w, h = size
    # floor shadow
    draw.ellipse((w * 0.22, h * 0.78, w * 0.78, h * 0.9), fill=(230, 218, 204))
    if shape == "bag":
        draw.rounded_rectangle((w * 0.28, h * 0.32, w * 0.72, h * 0.82), radius=40, fill=color)
        draw.arc((w * 0.38, h * 0.12, w * 0.62, h * 0.5), 180, 360, fill=color, width=28)
    elif shape == "pouch":
        draw.rounded_rectangle((w * 0.24, h * 0.4, w * 0.76, h * 0.8), radius=60, fill=color)
        draw.polygon([(w * 0.24, h * 0.42), (w * 0.5, h * 0.62), (w * 0.76, h * 0.42)],
                     fill=tuple(max(c - 25, 0) for c in color))
    else:
        draw.polygon([(w * 0.36, h * 0.18), (w * 0.64, h * 0.18), (w * 0.8, h * 0.34), (w * 0.7, h * 0.42),
                      (w * 0.66, h * 0.38), (w * 0.66, h * 0.84), (w * 0.34, h * 0.84), (w * 0.34, h * 0.38),
                      (w * 0.3, h * 0.42), (w * 0.2, h * 0.34)], fill=color)
    # a few stitches so pictures of the same colour still differ
    for _ in range(6):
        x, y = rnd.uniform(w * 0.32, w * 0.66), rnd.uniform(h * 0.45, h * 0.75)
        draw.line((x, y, x + 30, y), fill=(255, 255, 255), width=4)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = "Seed the local database with fake products, colours, cities and orders for manual testing."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Delete previously seeded demo data first.")

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo only runs with DEBUG on; it must never touch production data.")

        owner, _ = User.objects.get_or_create(username=DEMO_USERNAME)
        if options["reset"]:
            deleted = Item.objects.filter(created_by=owner).delete()[0]
            self.stdout.write(f"Deleted {deleted} demo rows.")

        if not User.objects.filter(username=ADMIN_USERNAME).exists():
            User.objects.create_superuser(ADMIN_USERNAME, password=ADMIN_PASSWORD)

        places = []
        for city_name, place_names in CITIES.items():
            city, _ = City.objects.get_or_create(name=city_name)
            places += [Place.objects.get_or_create(city=city, name=p)[0] for p in place_names]

        created = 0
        for n, (cat_name, name, price, desc, sizes, colors, is_sold) in enumerate(ITEMS):
            category, _ = Category.objects.get_or_create(name=cat_name)
            shape = SHAPES.get(cat_name, "bag" if n % 2 else "pouch")
            if Item.objects.filter(name=name, created_by=owner).exists():
                continue
            item = Item(category=category, name=name, price=price, description=desc,
                        sizes=sizes, is_sold=is_sold, created_by=owner)
            item.image.save(f"demo_{n}.jpg", _placeholder(colors[0][1], seed=n, shape=shape), save=False)
            item.save()
            for c, (color_name, hex_code, sold_out) in enumerate(colors):
                color = ItemColor.objects.create(item=item, name=color_name, hex_code=hex_code, is_sold_out=sold_out)
                for k in range(2):
                    picture = ItemColorImage(color=color)
                    picture.image.save(f"demo_{n}_{c}_{k}.jpg", _placeholder(hex_code, seed=n * 100 + c * 10 + k, shape=shape))
            created += 1

        # A few customer requests so the admin list isn't empty.
        rnd = random.Random(7)
        for customer in ("سارة", "رنا", "لين", "مايا"):
            item = rnd.choice(list(Item.objects.filter(created_by=owner, is_sold=False)))
            place = rnd.choice(places)
            ItemRequest.objects.get_or_create(
                item=item, customer_name=customer,
                defaults={"customer_phone": f"09{rnd.randint(10000000, 99999999)}", "city": place.city,
                          "place": place, "color": item.colors.first(), "message": "طلب تجريبي"})

        self.stdout.write(self.style.SUCCESS(
            f"Created {created} products in {Category.objects.count()} categories, "
            f"{City.objects.count()} cities. Admin login: {ADMIN_USERNAME} / {ADMIN_PASSWORD}"))
