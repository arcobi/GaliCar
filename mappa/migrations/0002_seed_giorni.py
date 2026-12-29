from django.db import migrations


GIORNI = [
    (1, "Lunedì"),
    (2, "Martedì"),
    (3, "Mercoledì"),
    (4, "Giovedì"),
    (5, "Venerdì"),
    (6, "Sabato"),
    (7, "Domenica"),
]


def seed_giorni(apps, schema_editor):
    Giorno = apps.get_model("mappa", "Giorno")
    for indice, nome in GIORNI:
        Giorno.objects.get_or_create(indice=indice, defaults={"nome": nome})


class Migration(migrations.Migration):

    dependencies = [
        ("mappa", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_giorni, migrations.RunPython.noop),
    ]
