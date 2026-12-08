from django.db import migrations

NEW_CATEGORIES = ("ألبسة", "هاندميد")


def add_categories(apps, schema_editor):
    Category = apps.get_model("item", "Category")
    for name in NEW_CATEGORIES:
        Category.objects.get_or_create(name=name)


def remove_categories(apps, schema_editor):
    Category = apps.get_model("item", "Category")
    # Only remove them if they are still empty, never delete products.
    Category.objects.filter(name__in=NEW_CATEGORIES, items__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("item", "0007_item_sizes"),
    ]

    operations = [
        migrations.RunPython(add_categories, remove_categories),
    ]
