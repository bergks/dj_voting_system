from django.db import migrations, models


def transfer_auth_accounts(apps, schema_editor):
    User = apps.get_model('user', 'User')
    OldUser = apps.get_model('auth', 'User')
    LogEntry = apps.get_model('admin', 'LogEntry')
    connection = schema_editor.connection
    log_table = LogEntry._meta.db_table

    with connection.cursor() as cursor:
        constraints = connection.introspection.get_constraints(cursor, log_table)
        if not any(item['foreign_key'] == ('auth_user', 'id') for item in constraints.values()):
            return

        # У подменённой модели auth.User в историческом состоянии нет доступного менеджера.
        cursor.execute(
            'SELECT id, username, password, first_name, last_name, email, '
            'is_active, is_staff, is_superuser, last_login, date_joined FROM auth_user'
        )
        columns = [column[0] for column in cursor.description]
        accounts = [dict(zip(columns, row)) for row in cursor.fetchall()]
        cursor.execute('SELECT user_id, group_id FROM auth_user_groups')
        memberships = cursor.fetchall()
        cursor.execute('SELECT user_id, permission_id FROM auth_user_user_permissions')
        permissions = cursor.fetchall()

    users = User.objects.using(connection.alias)
    transferred = {}
    for account in accounts:
        old_id = account.pop('id')
        for field in ('last_login', 'date_joined'):
            account[field] = connection.ops.convert_datetimefield_value(account[field], None, connection)
        username = account['username']
        number = 1
        while users.filter(username__iexact=account['username']).exists():
            account['username'] = f'{username[:120]}_legacy_{old_id}_{number}'
            number += 1
        transferred[old_id] = users.create(**account)

    for old_id, group_id in memberships:
        transferred[old_id].groups.add(group_id)
    for old_id, permission_id in permissions:
        transferred[old_id].user_permissions.add(permission_id)

    # На старой SQLite-базе внешний ключ журнала всё ещё указывает на auth_user.
    new_field = LogEntry._meta.get_field('user')
    old_field = new_field.clone()
    old_field.set_attributes_from_name('user')
    old_field.model = LogEntry
    old_field.remote_field.model = OldUser
    schema_editor.alter_field(LogEntry, old_field, new_field)

    if transferred:
        LogEntry.objects.using(connection.alias).update(user_id=models.Case(
            *(models.When(user_id=old_id, then=models.Value(user.pk)) for old_id, user in transferred.items()),
            default=models.F('user_id'),
            output_field=models.BigIntegerField(),
        ))


class Migration(migrations.Migration):

    dependencies = [
        ('admin', '0003_logentry_add_action_flag_choices'),
        ('user', '0003_alter_user_managers_remove_user_name_and_more'),
    ]

    operations = [
        migrations.RunPython(transfer_auth_accounts),
    ]
