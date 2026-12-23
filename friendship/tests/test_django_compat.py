from importlib import import_module

from django.apps import apps
from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.template import Context, Template
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from friendship.models import Follow, Friend, FriendshipRequest


class CompatTests(TestCase):

    def test_imports_and_check(self):
        for name in ('admin', 'models', 'signals', 'urls', 'views', 'templatetags.friendshiptags'):
            import_module('friendship.%s' % name)
        call_command('check', verbosity=0)

    def test_no_pending_migrations(self):
        call_command('makemigrations', 'friendship', check_changes=True, dry_run=True, verbosity=0)

    def test_str(self):
        self.assertEqual(str(Friend(to_user_id=1, from_user_id=2)), 'User #1 is friends with #2')
        self.assertEqual(str(Follow(follower_id=1, followee_id=2)), 'User #1 follows #2')

    def test_template_tags(self):
        cache.clear()
        bob = User.objects.create_user('bob')
        amy = User.objects.create_user('amy')
        Friend.objects.add_friend(bob, amy).accept()
        template = Template('{% load friendshiptags %}{% friends user %}{% friend_count user %}')
        self.assertIn('amy', template.render(Context({'user': bob})))

    def test_admin_changelists(self):
        self.client.force_login(User.objects.create_superuser('admin', 'a@a.com', 'x'))
        with self.settings(ROOT_URLCONF='friendship.tests.admin_urls'):
            for model in (Follow, Friend, FriendshipRequest):
                url = reverse('admin:friendship_%s_changelist' % model._meta.model_name)
                self.assertEqual(self.client.get(url).status_code, 200)


class InitialMigrationTests(TransactionTestCase):
    """La 0001 no debe chocar con tablas que ya existen."""

    def test_existing_tables_are_kept(self):
        user = User.objects.create_user('bob')
        other = User.objects.create_user('amy')
        Follow.objects.create(follower=user, followee=other)

        executor = MigrationExecutor(connection)
        executor.recorder.record_unapplied('friendship', '0001_initial')
        call_command('migrate', 'friendship', verbosity=0)

        self.assertEqual(Follow.objects.count(), 1)
        self.assertIn(('friendship', '0001_initial'), MigrationExecutor(connection).loader.applied_migrations)

    def test_only_missing_tables_are_created(self):
        with connection.schema_editor() as editor:
            editor.delete_model(apps.get_model('friendship', 'Follow'))
        MigrationExecutor(connection).recorder.record_unapplied('friendship', '0001_initial')

        call_command('migrate', 'friendship', verbosity=0)

        self.assertIn(Follow._meta.db_table, connection.introspection.table_names())
