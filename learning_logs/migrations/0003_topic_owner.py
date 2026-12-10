from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def assign_existing_topics_to_sole_user(apps, schema_editor):
    Topic = apps.get_model("learning_logs", "Topic")
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    database = schema_editor.connection.alias
    unowned_topics = Topic.objects.using(database).filter(owner__isnull=True)

    if not unowned_topics.exists():
        return

    users = User.objects.using(database).order_by("pk")
    if users.count() != 1:
        raise RuntimeError(
            "Cannot assign existing topics automatically: expected exactly one "
            "user. Assign topic owners before applying this migration."
        )

    unowned_topics.update(owner_id=users.first().pk)


class Migration(migrations.Migration):
    dependencies = [
        ("learning_logs", "0002_entry"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="topic",
            name="owner",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(
            assign_existing_topics_to_sole_user,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="topic",
            name="owner",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
