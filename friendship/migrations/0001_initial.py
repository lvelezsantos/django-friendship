"""
Migración inicial, con el mismo nombre que la que se borró en 419a76f.

Hay instalaciones con las tablas ya creadas. Si su base tiene registrada
``friendship.0001_initial``, Django no la vuelve a ejecutar; si no la tiene,
las tablas existentes se dejan como están y solo se crean las que falten.

Antes de crear o registrar nada se comprueba que las tablas existentes tengan
las columnas y los unique del modelo; si no, la migración falla y dice qué falta.
"""
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class CreateModelIfTableMissing(migrations.CreateModel):

    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        model = to_state.apps.get_model(app_label, self.name)
        with schema_editor.connection.cursor() as cursor:
            tables = schema_editor.connection.introspection.table_names(cursor)

        if model._meta.db_table not in tables:
            super().database_forwards(app_label, schema_editor, from_state, to_state)


def missing_schema(connection, model):
    """Columnas y unique del modelo que faltan en su tabla, que ya existe."""
    opts = model._meta
    with connection.cursor() as cursor:
        columns = {c.name for c in connection.introspection.get_table_description(cursor, opts.db_table)}
        constraints = connection.introspection.get_constraints(cursor, opts.db_table).values()

    # Se comparan las columnas y no el nombre, que cambia según quién creó la tabla.
    # SQLite no marca la clave primaria como unique.
    existing = {frozenset(c['columns']) for c in constraints if c['unique'] or c['primary_key']}
    expected = [[f.column] for f in opts.local_fields if f.unique]
    expected += [[opts.get_field(name).column for name in names] for names in opts.unique_together]

    missing = ['columna %s' % f.column for f in opts.local_fields if f.column not in columns]
    missing += ['unique (%s)' % ', '.join(u) for u in expected if frozenset(u) not in existing]
    return missing


class Migration(migrations.Migration):

    initial = True

    def apply(self, project_state, schema_editor, collect_sql=False):
        connection = schema_editor.connection
        state_apps = self.mutate_state(project_state).apps
        tables = connection.introspection.table_names()
        errors = []
        for operation in self.operations:
            model = state_apps.get_model(self.app_label, operation.name)
            if model._meta.db_table in tables and operation.allow_migrate_model(connection.alias, model):
                missing = missing_schema(connection, model)
                if missing:
                    errors.append('%s: falta %s' % (model._meta.db_table, ', '.join(missing)))
        if errors:
            raise RuntimeError(
                'friendship.0001_initial no se aplicó: hay tablas que ya existen y no coinciden '
                'con el modelo. %s. Corrija las tablas y vuelva a ejecutar migrate.' % '; '.join(errors)
            )
        return super().apply(project_state, schema_editor, collect_sql)

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        CreateModelIfTableMissing(
            name='Follow',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created', models.DateTimeField(default=django.utils.timezone.now)),
                ('followee', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='followers', to=settings.AUTH_USER_MODEL)),
                ('follower', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='following', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Following Relationship',
                'verbose_name_plural': 'Following Relationships',
                'unique_together': {('follower', 'followee')},
            },
        ),
        CreateModelIfTableMissing(
            name='Friend',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created', models.DateTimeField(default=django.utils.timezone.now)),
                ('from_user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='_unused_friend_relation', to=settings.AUTH_USER_MODEL)),
                ('to_user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='friends', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Friend',
                'verbose_name_plural': 'Friends',
                'unique_together': {('from_user', 'to_user')},
            },
        ),
        CreateModelIfTableMissing(
            name='FriendshipRequest',
            fields=[
                ('id', models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('message', models.TextField(blank=True, verbose_name='Message')),
                ('created', models.DateTimeField(default=django.utils.timezone.now)),
                ('rejected', models.DateTimeField(blank=True, null=True)),
                ('viewed', models.DateTimeField(blank=True, null=True)),
                ('from_user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='friendship_requests_sent', to=settings.AUTH_USER_MODEL)),
                ('to_user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='friendship_requests_received', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'verbose_name': 'Friendship Request',
                'verbose_name_plural': 'Friendship Requests',
                'unique_together': {('from_user', 'to_user')},
            },
        ),
    ]
