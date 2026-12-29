from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase

from .models import Studente, VerificaEmail


class ProfiloTests(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(username="mario", password="password123")
        self.user2 = User.objects.create_user(username="luigi", password="password123")

    def _complete_student(self, user, nome="Mario"):
        return Studente.objects.create(
            utente=user,
            nome=nome,
            cognome="Rossi",
            eta=17,
            classe=4,
            sezione="A",
            email=f"{user.username}@example.com",
            primo_accesso=True,
        )

    def test_login_required_and_post_only_logout(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 302)
        self.assertIn("/accounts/login/", res["Location"])
        self.assertEqual(self.client.get("/accounts/login/").status_code, 200)

        self._complete_student(self.user1)
        self.client.force_login(self.user1)
        self.assertEqual(self.client.get("/accounts/logout").status_code, 405)
        res_out = self.client.post("/accounts/logout")
        self.assertEqual(res_out.status_code, 302)
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_first_login_onboarding_and_email_verification(self):
        self.client.force_login(self.user1)
        # StudenteExistsMiddleware auto-creates Studente and redirects to registration
        res = self.client.get("/")
        self.assertEqual(res.status_code, 302)
        studente = Studente.objects.get(utente=self.user1)
        self.assertEqual(res["Location"], f"/accounts/registration/{studente.id}")

        # Logout still works before completing onboarding
        res_out = self.client.post("/accounts/logout")
        self.assertEqual(res_out.status_code, 302)

        # Complete onboarding -> sends confirmation email
        self.client.force_login(self.user1)
        res_reg = self.client.post(f"/accounts/registration/{studente.id}", {
            "nome": "Mario",
            "cognome": "Rossi",
            "eta": 17,
            "classe": 4,
            "sezione": "B",
            "email": "mario@example.com",
        })
        self.assertEqual(res_reg.status_code, 302)
        self.assertEqual(res_reg["Location"], "/conferma/email")
        studente.refresh_from_db()
        self.assertTrue(studente.primo_accesso)
        self.assertEqual(len(mail.outbox), 1)

        codice = VerificaEmail.objects.get(studente=studente).codice
        # Wrong code rejected
        res_bad = self.client.post("/conferma/email", {"codice": "WRONG123"})
        self.assertEqual(res_bad.status_code, 200)
        studente.refresh_from_db()
        self.assertFalse(studente.email_confermata)

        # Valid code (case-insensitive) confirms email
        res_ok = self.client.post("/conferma/email", {"codice": codice.lower()})
        self.assertEqual(res_ok.status_code, 302)
        studente.refresh_from_db()
        self.assertTrue(studente.email_confermata)

    def test_cannot_edit_other_students_registration_or_photo(self):
        s1 = self._complete_student(self.user1, "Mario")
        s2 = self._complete_student(self.user2, "Luigi")
        self.client.force_login(self.user1)

        self.assertEqual(self.client.get(f"/accounts/registration/{s2.id}").status_code, 404)
        self.assertEqual(self.client.get(f"/aggiungi/foto_profilo/{s2.id}").status_code, 404)
        self.assertEqual(self.client.get(f"/aggiungi/foto_profilo/{s1.id}").status_code, 200)
        self.assertEqual(self.client.get("/profilo").status_code, 200)
        self.assertEqual(self.client.get(f"/profilo/{s2.id}").status_code, 200)
