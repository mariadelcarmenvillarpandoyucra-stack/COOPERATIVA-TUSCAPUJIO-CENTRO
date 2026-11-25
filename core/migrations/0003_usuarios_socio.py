from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0002_solicitudespagoqr_detallessolicitudpagoqr"),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunSQL(
                    sql=(
                        "DO $migration$ "
                        "DECLARE usuarios_table regclass := to_regclass('usuarios'); "
                        "BEGIN "
                        "IF usuarios_table IS NOT NULL THEN "
                        "IF NOT EXISTS (SELECT 1 FROM information_schema.columns "
                        "WHERE table_schema = current_schema() "
                        "AND table_name = 'usuarios' AND column_name = 'id_socio') THEN "
                        "ALTER TABLE usuarios ADD COLUMN id_socio integer NULL; "
                        "END IF; "
                        "IF NOT EXISTS (SELECT 1 FROM pg_constraint "
                        "WHERE conname = 'usuarios_id_socio_fk' "
                        "AND conrelid = usuarios_table) THEN "
                        "ALTER TABLE usuarios ADD CONSTRAINT usuarios_id_socio_fk "
                        "FOREIGN KEY (id_socio) REFERENCES socios (id_socio); "
                        "END IF; "
                        "END IF; "
                        "END $migration$"
                    ),
                    reverse_sql=(
                        "DO $migration$ "
                        "DECLARE usuarios_table regclass := to_regclass('usuarios'); "
                        "BEGIN "
                        "IF usuarios_table IS NOT NULL THEN "
                        "IF EXISTS (SELECT 1 FROM pg_constraint "
                        "WHERE conname = 'usuarios_id_socio_fk' "
                        "AND conrelid = usuarios_table) THEN "
                        "ALTER TABLE usuarios DROP CONSTRAINT usuarios_id_socio_fk; "
                        "END IF; "
                        "IF EXISTS (SELECT 1 FROM information_schema.columns "
                        "WHERE table_schema = current_schema() "
                        "AND table_name = 'usuarios' AND column_name = 'id_socio') THEN "
                        "ALTER TABLE usuarios DROP COLUMN id_socio; "
                        "END IF; "
                        "END IF; "
                        "END $migration$"
                    ),
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name="usuarios",
                    name="id_socio",
                    field=models.ForeignKey(
                        blank=True,
                        db_column="id_socio",
                        null=True,
                        on_delete=django.db.models.deletion.DO_NOTHING,
                        to="core.socios",
                    ),
                ),
            ],
        ),
    ]
