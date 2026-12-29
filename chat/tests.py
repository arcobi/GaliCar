import asyncio

from channels.testing import WebsocketCommunicator
from django.contrib.auth.models import User
from django.test import Client, TestCase, TransactionTestCase

from GaliCar.routing import application
from profilo.models import Notification, Studente
from .models import Chat, Messaggio
from .templatetags.notifications import get_notification_count


class ChatHttpAndNotificationTests(TestCase):

    def setUp(self):
        self.u1 = User.objects.create_user(username="alice", password="password123")
        self.u2 = User.objects.create_user(username="bob", password="password123")
        self.u3 = User.objects.create_user(username="carol", password="password123")
        self.s1 = Studente.objects.create(utente=self.u1, nome="Alice", classe=4, sezione="A", primo_accesso=True)
        self.s2 = Studente.objects.create(utente=self.u2, nome="Bob", classe=4, sezione="A", primo_accesso=True)
        self.s3 = Studente.objects.create(utente=self.u3, nome="Carol", classe=4, sezione="A", primo_accesso=True)

    def test_unread_counts_for_both_sides_and_multi_digit_badge(self):
        c12 = Chat.get_or_create_between(self.s1, self.s2)
        c31 = Chat.get_or_create_between(self.s3, self.s1)  # s1 is studente_2 here
        self.assertEqual(c12, Chat.get_or_create_between(self.s2, self.s1))

        # 12 unread messages from s2 to s1, plus 2 unread messages from s3 to s1 -> 14 total for s1
        for i in range(1, 13):
            Messaggio.objects.create(indice=i, testo=f"msg {i}", studente=self.s2, chat=c12, visto=False)
        for i in range(1, 3):
            Messaggio.objects.create(indice=i, testo=f"hi {i}", studente=self.s3, chat=c31, visto=False)

        # Single badge with "12", not split per digit
        self.assertEqual(str(get_notification_count(self.s1, c12)), '<span class="uk-badge">12</span>')
        self.assertEqual(str(get_notification_count(self.s1, c31)), '<span class="uk-badge">2</span>')
        # Sender has 0 unread in c12
        self.assertEqual(str(get_notification_count(self.s2, c12)), "")

        # Context processor sums unread across both chats where s1 is studente_1 and studente_2
        self.client.force_login(self.u1)
        res_list = self.client.get("/chat")
        self.assertEqual(res_list.status_code, 200)
        self.assertEqual(res_list.context["notification_count"], 14)
        self.assertContains(res_list, "bob")
        self.assertContains(res_list, "carol")

        # Opening chat with bob marks bob's 12 messages seen (leaving 2 from carol)
        res_chat = self.client.get(f"/chat/{self.s2.id}")
        self.assertEqual(res_chat.status_code, 200)
        self.assertEqual(Messaggio.objects.filter(chat=c12, visto=False).count(), 0)
        self.assertEqual(self.client.get("/chat").context["notification_count"], 2)

        # Self-chat rejected
        self.assertEqual(self.client.get(f"/chat/{self.s1.id}").status_code, 404)


class ChatWebSocketTests(TransactionTestCase):

    def setUp(self):
        self.u1 = User.objects.create_user(username="ws_alice", password="password123")
        self.u2 = User.objects.create_user(username="ws_bob", password="password123")
        self.s1 = Studente.objects.create(utente=self.u1, nome="Alice", classe=4, sezione="A", primo_accesso=True)
        self.s2 = Studente.objects.create(utente=self.u2, nome="Bob", classe=4, sezione="A", primo_accesso=True)

    def _ws_headers(self, user=None):
        headers = [(b"host", b"localhost"), (b"origin", b"http://localhost")]
        if user is not None:
            client = Client()
            client.force_login(user)
            session_id = client.cookies["sessionid"].value
            headers.append((b"cookie", f"sessionid={session_id}".encode()))
        return headers

    def test_unauthenticated_and_invalid_chat_websockets_rejected(self):
        anon_headers = self._ws_headers(None)
        u1_headers = self._ws_headers(self.u1)

        async def run():
            anon = WebsocketCommunicator(application, f"/chat/{self.s2.id}", headers=anon_headers)
            connected, code = await anon.connect()
            self.assertFalse(connected)
            self.assertEqual(code, 4401)

            anon_unknown = WebsocketCommunicator(application, "/nonexistent/", headers=anon_headers)
            connected, code = await anon_unknown.connect()
            self.assertFalse(connected)
            self.assertEqual(code, 4401)

            self_chat = WebsocketCommunicator(application, f"/chat/{self.s1.id}", headers=u1_headers)
            connected, code = await self_chat.connect()
            self.assertFalse(connected)
            self.assertEqual(code, 4404)

            missing = WebsocketCommunicator(application, "/chat/999999", headers=u1_headers)
            connected, code = await missing.connect()
            self.assertFalse(connected)
            self.assertEqual(code, 4404)

        asyncio.run(run())

    def test_two_students_exchange_messages_over_websocket(self):
        u1_headers = self._ws_headers(self.u1)
        u2_headers = self._ws_headers(self.u2)

        async def run():
            c1 = WebsocketCommunicator(application, f"/chat/{self.s2.id}", headers=u1_headers)
            c2 = WebsocketCommunicator(application, f"/chat/{self.s1.id}", headers=u2_headers)
            ok1, _ = await c1.connect()
            ok2, _ = await c2.connect()
            self.assertTrue(ok1)
            self.assertTrue(ok2)

            # Empty whitespace message is ignored
            await c1.send_json_to({"message_text": "   "})
            await c1.send_json_to({"message_text": "Ciao Bob, partiamo alle 7:45?"})
            msg1 = await c1.receive_json_from()
            msg2 = await c2.receive_json_from()
            self.assertEqual(msg1["text"], "Ciao Bob, partiamo alle 7:45?")
            self.assertEqual(msg1["sent_by"], "ws_alice")
            self.assertEqual(msg1, msg2)

            await c1.disconnect()
            await c2.disconnect()

        asyncio.run(run())
        self.assertEqual(Messaggio.objects.count(), 1)
        notif = Notification.objects.get(user=self.s2)
        self.assertEqual(notif.redirect_url, f"/chat/{self.s1.id}")
