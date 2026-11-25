from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0003_usuarios_socio"),
    ]

    operations = [
        migrations.RunSQL(
            sql=(
                "DO $migration$ "
                "DECLARE roles_table regclass := to_regclass('roles'); "
                "sequence_name text; "
                "max_role_id bigint; "
                "sequence_value bigint; "
                "BEGIN "
                "IF roles_table IS NOT NULL THEN "
                "IF NOT EXISTS (SELECT 1 FROM roles WHERE id_rol = 5) THEN "
                "INSERT INTO roles (id_rol, nombre, descripcion, estado) "
                "VALUES (5, 'Socio', 'Acceso al portal de socios', 'ACTIVO'); "
                "END IF; "
                "sequence_name := pg_get_serial_sequence('roles', 'id_rol'); "
                "IF sequence_name IS NOT NULL THEN "
                "EXECUTE format('SELECT last_value FROM %s', sequence_name::regclass) "
                "INTO sequence_value; "
                "SELECT COALESCE(MAX(id_rol), 1) INTO max_role_id FROM roles; "
                "PERFORM setval(sequence_name::regclass, "
                "GREATEST(max_role_id, COALESCE(sequence_value, 1)), true); "
                "END IF; "
                "END IF; "
                "END $migration$"
            ),
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
