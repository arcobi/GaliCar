import datetime
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase

from profilo.models import Studente
from .models import Giorno, Posizione, Tragitto
from .views import e_contenuto


class MappaTests(TestCase):

    def setUp(self):
        self.user1 = User.objects.create_user(username="driver", password="password123")
        self.user2 = User.objects.create_user(username="rider", password="password123")
        self.s1 = Studente.objects.create(
            utente=self.user1, nome="Anna", cognome="Bianchi", eta=18, classe=5, sezione="A", primo_accesso=True
        )
        self.s2 = Studente.objects.create(
            utente=self.user2, nome="Luca", cognome="Verdi", eta=17, classe=4, sezione="B", primo_accesso=True
        )
        # Perugia -> Assisi (~20 km apart)
        self.perugia = Posizione.objects.create(
            studente=self.s1, lat=Decimal("43.1107168"), lon=Decimal("12.3908279"), nome="Perugia"
        )
        self.assisi = Posizione.objects.create(
            studente=self.s1, lat=Decimal("43.0706725"), lon=Decimal("12.6195725"), nome="Assisi"
        )
        # Ponte San Giovanni lies directly on the Perugia-Assisi corridor
        self.psg = Posizione.objects.create(
            studente=self.s2, lat=Decimal("43.0908000"), lon=Decimal("12.4390000"), nome="Ponte San Giovanni"
        )
        # Rome is ~140 km south
        self.roma = Posizione.objects.create(
            studente=self.s2, lat=Decimal("41.9027835"), lon=Decimal("12.4963655"), nome="Roma"
        )

    def test_giorni_seeded_by_migration(self):
        self.assertEqual(Giorno.objects.count(), 7)
        self.assertEqual(list(Giorno.objects.order_by("indice").values_list("indice", flat=True)), [1, 2, 3, 4, 5, 6, 7])

    def test_e_contenuto_km_geometry(self):
        self.assertTrue(
            e_contenuto(
                self.psg.lat, self.psg.lon,
                self.perugia.lat, self.perugia.lon,
                self.assisi.lat, self.assisi.lon,
                delta=5,
            )
        )
        self.assertFalse(
            e_contenuto(
                self.roma.lat, self.roma.lon,
                self.perugia.lat, self.perugia.lon,
                self.assisi.lat, self.assisi.lon,
                delta=5,
            )
        )

    def test_aggiungi_posizione_post_and_ownership_on_delete(self):
        self.client.force_login(self.user1)

        # GET must not create a location
        res_get = self.client.get("/aggiungi/posizione?lat=43.11&lon=12.39&name=Via+Test")
        self.assertEqual(res_get.status_code, 200)
        self.assertFalse(Posizione.objects.filter(nome="Via Test").exists())

        # POST creates location and ignores unsafe external next redirect
        res_post = self.client.post("/aggiungi/posizione", {
            "lat": "43.1100000",
            "lon": "12.3900000",
            "name": "Scuola",
            "next": "//evil.example",
        })
        self.assertEqual(res_post.status_code, 302)
        self.assertEqual(res_post["Location"], "/posizioni")
        pos = Posizione.objects.get(studente=self.s1, nome="Scuola")

        # Another student cannot view or delete it
        self.client.force_login(self.user2)
        self.assertEqual(self.client.get(f"/elimina/posizione/{pos.id}").status_code, 404)
        self.assertEqual(self.client.post(f"/elimina/posizione/{pos.id}").status_code, 404)
        self.assertTrue(Posizione.objects.filter(id=pos.id).exists())

        # Owner can delete
        self.client.force_login(self.user1)
        res_del = self.client.post(f"/elimina/posizione/{pos.id}")
        self.assertEqual(res_del.status_code, 302)
        self.assertFalse(Posizione.objects.filter(id=pos.id).exists())

    def test_aggiungi_tragitto_saves_giorni_m2m_and_mappa_shows_today(self):
        self.client.force_login(self.user1)
        today_weekday = datetime.date.today().weekday() + 1
        giorno_oggi = Giorno.objects.get(indice=today_weekday)

        res = self.client.post("/aggiungi/tragitto", {
            "partenza": self.perugia.id,
            "arrivo": self.assisi.id,
            "capienza": 3,
            "orario_partenza": "07:30",
            "orario_arrivo": "08:00",
            "si_ripete": "on",
            "giorni": [giorno_oggi.id],
        })
        self.assertEqual(res.status_code, 302)
        tragitto = Tragitto.objects.get(studente=self.s1)
        self.assertEqual(list(tragitto.giorni.all()), [giorno_oggi])

        # Mappa renders today's route with OpenStreetMap tiles (no Mapbox token)
        res_map = self.client.get("/mappa")
        self.assertEqual(res_map.status_code, 200)
        self.assertContains(res_map, "tile.openstreetmap.org")
        self.assertNotContains(res_map, "mapbox")
        self.assertContains(res_map, "Perugia")

        # Non-owner cannot delete route
        self.client.force_login(self.user2)
        self.assertEqual(self.client.post(f"/elimina/tragitto/{tragitto.id}").status_code, 404)

    def test_cerca_filters_by_date_time_and_detour(self):
        target_date = datetime.date(2026, 5, 4)  # Monday (weekday=0 -> indice=1)
        lunedi = Giorno.objects.get(indice=1)
        t_match = Tragitto.objects.create(
            studente=self.s1,
            partenza=self.perugia,
            arrivo=self.assisi,
            capienza=3,
            orario_partenza=datetime.time(7, 45),
            orario_arrivo=datetime.time(8, 15),
            si_ripete=True,
        )
        t_match.giorni.add(lunedi)

        self.client.force_login(self.user2)

        # Matches Ponte San Giovanni within 5 km and 07:30 +/- 30 min on Monday
        res_ok = self.client.post("/cerca", {
            "data": "04/05/2026",
            "ora": "07:30",
            "delta_minuti": 30,
            "partenza": self.psg.id,
            "delta_kilometri": 5,
        })
        self.assertEqual(res_ok.status_code, 200)
        self.assertEqual(list(res_ok.context["tragitti"]), [t_match])

        # Excludes Roma (far outside 5 km)
        res_far = self.client.post("/cerca", {
            "data": "04/05/2026",
            "ora": "07:30",
            "delta_minuti": 30,
            "partenza": self.roma.id,
            "delta_kilometri": 5,
        })
        self.assertEqual(res_far.status_code, 200)
        self.assertEqual(list(res_far.context["tragitti"]), [])

        # Excludes outside time window (10:00 +/- 15 min)
        res_late = self.client.post("/cerca", {
            "data": "04/05/2026",
            "ora": "10:00",
            "delta_minuti": 15,
            "partenza": self.psg.id,
            "delta_kilometri": 5,
        })
        self.assertEqual(res_late.status_code, 200)
        self.assertEqual(list(res_late.context["tragitti"]), [])
