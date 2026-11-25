from io import BytesIO
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.contrib.auth.hashers import check_password, make_password
from django.contrib.sessions.middleware import SessionMiddleware
from django.test import RequestFactory, SimpleTestCase
from openpyxl import load_workbook

from .views import (
    _periodo_id_filtro,
    _respuesta_reporte_excel,
    _verificar_password_usuario,
    login_view,
)


class InformePeriodoTests(SimpleTestCase):
    def test_valores_sin_seleccion_no_se_tratan_como_id_de_periodo(self):
        factory = RequestFactory()

        self.assertIsNone(
            _periodo_id_filtro(factory.get("/informes/cobranza/excel/?periodo=None"))
        )
        self.assertIsNone(
            _periodo_id_filtro(factory.get("/informes/consumos/excel/?periodo="))
        )
        self.assertEqual(
            _periodo_id_filtro(
                factory.get("/informes/cobranza/excel/?periodo=12")
            ),
            "12",
        )


class InformeExcelTests(SimpleTestCase):
    def test_reporte_excel_tiene_encabezados_filtros_y_total(self):
        response = _respuesta_reporte_excel(
            "reporte.xlsx",
            "Informe de prueba",
            ["Socio", "Saldo (Bs)"],
            [["SOC-001", 12.5]],
            [18, 20],
            {2: '"Bs " #,##0.00'},
            ["TOTAL", 12.5],
        )

        libro = load_workbook(BytesIO(response.content))
        hoja = libro["Reporte"]

        self.assertEqual(
            response["Content-Type"],
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        self.assertEqual(hoja["A1"].value, "Informe de prueba")
        self.assertEqual(hoja["A4"].value, "Socio")
        self.assertEqual(hoja["B5"].value, 12.5)
        self.assertEqual(hoja["A6"].value, "TOTAL")
        self.assertEqual(hoja.freeze_panes, "A5")
        self.assertEqual(hoja.auto_filter.ref, "A4:B5")


class InicioSesionTests(SimpleTestCase):
    def test_password_legacy_se_valida_y_se_actualiza_a_hash(self):
        usuario = SimpleNamespace(
            id_usuario=7,
            id_rol_id=1,
            password="clave-anterior",
            save=Mock(),
        )
        factory = RequestFactory()
        request = factory.post(
            "/login/",
            {
                "nombre_usuario": "administrador",
                "password": "clave-anterior",
            },
        )
        SessionMiddleware(lambda current_request: None).process_request(request)

        with patch("core.views.Usuarios.objects.filter") as usuarios:
            usuarios.return_value.first.return_value = usuario
            response = login_view(request)

        usuarios.assert_called_once_with(
            nombre_usuario="administrador",
            estado__iexact="ACTIVO",
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(request.session["id_usuario"], 7)
        usuario.save.assert_called_once_with(update_fields=["password"])
        self.assertTrue(check_password("clave-anterior", usuario.password))

    def test_password_incorrecta_no_se_acepta(self):
        self.assertEqual(
            _verificar_password_usuario("clave-anterior", "otra-clave"),
            (False, True),
        )

    def test_password_hash_se_verifica_sin_reescribirlo(self):
        password_hash = make_password("clave-segura")

        self.assertEqual(
            _verificar_password_usuario(password_hash, "clave-segura"),
            (True, False),
        )
        self.assertEqual(
            _verificar_password_usuario(password_hash, "clave-incorrecta"),
            (False, False),
        )
