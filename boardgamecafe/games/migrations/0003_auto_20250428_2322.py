from django.db import migrations


def convert_charfield_to_json(apps, schema_editor):
    Game = apps.get_model('games', 'Game')
    for game in Game.objects.all():
        # تبدیل mechanics
        if game.mechanics and game.mechanics.strip():  # اگر رشته خالی نیست
            # فرض می‌کنیم رشته‌ها با کاما جدا شدن (مثلاً "mechanic1,mechanic2")
            game.mechanics = [m.strip() for m in game.mechanics.split(',')]
        else:
            game.mechanics = []  # اگر خالیه، به لیست خالی تبدیل کن

        # تبدیل domains
        if game.domains and game.domains.strip():  # اگر رشته خالی نیست
            game.domains = [d.strip() for d in game.domains.split(',')]
        else:
            game.domains = []  # اگر خالیه، به لیست خالی تبدیل کن

        game.save()


class Migration(migrations.Migration):
    dependencies = [
        ('games', '0002_alter_game_complexity_average'),  # جایگزین با نام مهاجرت قبلی
    ]

    operations = [
        migrations.RunPython(convert_charfield_to_json, reverse_code=migrations.RunPython.noop),
    ]