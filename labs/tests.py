import json
from datetime import timedelta

from django.core.management import call_command
from django.test import TestCase

from labs.models import Lab, LabProgress, Participant, Question


def login(client, name="Tester"):
    r = client.post("/login/", {"name": name, "next": "/"})
    assert r.status_code == 302, r.status_code


def start(client, slug):
    r = client.post(f"/labs/{slug}/api/machine/", json.dumps({"action": "start"}), content_type="application/json")
    assert r.json()["timer"]["started"]


class OffensiveLabFlowTests(TestCase):
    """Walk through the whole Offensive lab exactly like a learner would."""

    def setUp(self):
        call_command("seed_labs", verbosity=0)
        self.lab = Lab.objects.get(slug="offensive-security-intro")
        self.base = f"/labs/{self.lab.slug}/api/"
        self.q = {(q.task.number, q.order): q for q in Question.objects.filter(task__lab=self.lab)}
        login(self.client)
        self.assertEqual(self.client.get(f"/labs/{self.lab.slug}/").status_code, 200)
        start(self.client, self.lab.slug)

    def answer(self, key, value):
        r = self.client.post(self.base + "answer/", json.dumps({"question": self.q[key].id, "answer": value}),
                             content_type="application/json")
        return r.status_code, r.json()

    def term(self, cmd):
        return self.client.post("/env/offensive/api/terminal/", json.dumps({"command": cmd}),
                                content_type="application/json").json()

    def test_full_walkthrough(self):
        # Task 2 is locked until Task 1 is solved
        status, _ = self.answer((2, 1), "8881")
        self.assertEqual(status, 403)

        # Task 1 — multiple choice
        mike = self.q[(1, 1)].choices.get(text_en="Mike")
        sarah = self.q[(1, 1)].choices.get(text_en="Sarah")
        self.assertFalse(self.answer((1, 1), str(mike.id))[1]["correct"])
        self.assertTrue(self.answer((1, 1), str(sarah.id))[1]["correct"])

        # Task 2 — must open the site first
        self.assertTrue(self.answer((2, 1), "8881")[1].get("need_event"))
        home = self.client.get("/env/offensive/sim/fakebank/")
        self.assertContains(home, "Bank Account Number")
        self.assertContains(home, "Aymen")
        self.assertNotContains(home, "Benjamin")
        self.assertContains(home, "-$1,232")
        self.assertTrue(self.answer((2, 1), "8881")[1]["correct"])

        # Task 3 — dirb scan
        self.assertTrue(self.answer((3, 1), "http://fakebank.thm/bank-transfer")[1].get("need_event"))
        self.assertIn("Invalid URL", json.dumps(self.term("dirb fakebank.thm")))
        out = json.dumps(self.term("dirb http://fakebank.thm"))
        self.assertIn("/bank-transfer (CODE:200", out)
        self.assertIn("/images (CODE:301", out)
        self.assertFalse(self.answer((3, 1), "http://fakebank.thm/images")[1]["correct"])
        self.assertTrue(self.answer((3, 1), "http://fakebank.thm/bank-transfer")[1]["correct"])

        # Task 4 — secure fix + exploit the hidden admin page
        self.assertTrue(self.answer((4, 1), "require login")[1]["correct"])
        self.assertTrue(self.answer((4, 2), "BANK HACKED")[1].get("need_event"))
        r = self.client.post("/env/offensive/sim/fakebank/bank-transfer", {"account": "8881", "amount": "1000"})
        self.assertNotContains(r, "BANK HACKED")
        r = self.client.post("/env/offensive/sim/fakebank/bank-transfer", {"account": "8881", "amount": "2000"})
        self.assertContains(r, "BANK HACKED")
        self.assertFalse(self.answer((4, 2), "bank hacked")[1]["correct"])  # ALL CAPS required
        status, data = self.answer((4, 2), "BANK HACKED")
        self.assertTrue(data["correct"])
        self.assertEqual(data["progress"]["percent"], 100)
        self.assertTrue(data["progress"]["completed"])

    def test_hint_and_reveal(self):
        r = self.client.post(self.base + "hint/", json.dumps({"question": self.q[(1, 1)].id}),
                             content_type="application/json").json()
        self.assertIn("attacker", r["hint"])
        r = self.client.post(self.base + "reveal/", json.dumps({"question": self.q[(1, 1)].id}),
                             content_type="application/json").json()
        self.assertEqual(r["answer"], "Sarah")

    def test_fakebank_errors(self):
        self.assertEqual(self.client.get("/env/offensive/sim/fakebank/images").status_code, 403)
        self.assertEqual(self.client.get("/env/offensive/sim/fakebank/admin").status_code, 404)


class AuthTimerLeaderboardTests(TestCase):
    def setUp(self):
        call_command("seed_labs", verbosity=0)
        self.slug = "offensive-security-intro"

    def test_login_required(self):
        r = self.client.get(f"/labs/{self.slug}/")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/login/", r["Location"])
        r = self.client.post(f"/labs/{self.slug}/api/answer/", "{}", content_type="application/json")
        self.assertEqual(r.status_code, 401)

    def test_same_name_resumes(self):
        login(self.client, "Imad Aymen")
        self.client.get("/logout/")
        login(self.client, "imad aymen")
        self.assertEqual(Participant.objects.count(), 1)

    def test_timer_gate_and_expiry(self):
        login(self.client)
        q = Question.objects.get(task__lab__slug=self.slug, task__number=1)
        sarah = q.choices.get(text_en="Sarah")
        body = json.dumps({"question": q.id, "answer": str(sarah.id)})
        r = self.client.post(f"/labs/{self.slug}/api/answer/", body, content_type="application/json")
        self.assertEqual(r.status_code, 403)  # not started
        start(self.client, self.slug)
        p = LabProgress.objects.get()
        p.timer_started_at = p.timer_started_at - timedelta(minutes=p.lab.time_limit_minutes + 1)
        p.save()
        r = self.client.post(f"/labs/{self.slug}/api/answer/", body, content_type="application/json")
        self.assertEqual(r.status_code, 403)
        self.assertTrue(r.json().get("expired"))

    def test_leaderboard(self):
        login(self.client, "Alice")
        start(self.client, self.slug)
        r = self.client.get(f"/leaderboard/?lab={self.slug}")
        self.assertContains(r, "Alice")

    def test_arabic(self):
        login(self.client)
        self.client.get("/lang/ar/?next=/")
        r = self.client.get(f"/labs/{self.slug}/")
        self.assertContains(r, 'dir="rtl"')
        self.assertContains(r, "ابدأ المختبر")
        self.assertContains(r, "فكّر مثل المخترق")


class DefensiveLabFlowTests(TestCase):
    def setUp(self):
        call_command("seed_labs", verbosity=0)
        self.slug = "defensive-security-intro"
        self.q = {q.task.number: q for q in Question.objects.filter(task__lab__slug=self.slug)}
        login(self.client)
        self.assertEqual(self.client.get(f"/labs/{self.slug}/").status_code, 200)
        start(self.client, self.slug)

    def post(self, url, data=None):
        return self.client.post(url, json.dumps(data or {}), content_type="application/json").json()

    def answer(self, n, value):
        return self.post(f"/labs/{self.slug}/api/answer/", {"question": self.q[n].id, "answer": value})

    def test_full_walkthrough(self):
        false = self.q[1].choices.get(text_en="False")
        self.assertTrue(self.answer(1, str(false.id))["correct"])

        for page in ("events", "dashboard", "network", "accounts", "intel", "report"):
            self.assertEqual(self.client.get(f"/env/defensive/soc/{page}/").status_code, 200)

        self.assertTrue(self.answer(2, "dave.saunders").get("need_event"))
        self.assertEqual(self.post("/env/defensive/api/reveal/", {"field": "username"})["value"], "dave.saunders")
        self.assertTrue(self.answer(2, "dave.saunders")["correct"])

        self.assertTrue(self.answer(3, "THM{ACCOUNT-LOCKED}").get("need_event"))
        self.assertFalse(self.post("/env/defensive/api/lock/", {"username": "sarah.chen"})["ok"])
        r = self.post("/env/defensive/api/lock/", {"username": "dave.saunders"})
        self.assertEqual(r["flag"], "THM{ACCOUNT-LOCKED}")
        self.assertTrue(self.answer(3, "THM{ACCOUNT-LOCKED}")["correct"])

        self.assertFalse(self.post("/env/defensive/api/intel/", {"page": "/home", "username": "dave.saunders"})["ok"])
        r = self.post("/env/defensive/api/intel/", {"page": "/login", "username": "dave.saunders"})
        self.assertEqual(r["flag"], "THM{INTEL-UPDATED}")
        self.assertTrue(self.answer(4, "THM{INTEL-UPDATED}")["correct"])

        self.assertFalse(self.post("/env/defensive/api/report/submit/")["ok"])
        self.assertFalse(self.post("/env/defensive/api/report/fill/", {"field": "ip", "value": "8.8.8.8"})["correct"])
        for field, value in [("attack_type", "Brute Force"), ("actor", "ShadowFigures"), ("ip", "203.0.113.7"),
                             ("username", "dave.saunders"), ("page", "/login")]:
            self.assertTrue(self.post("/env/defensive/api/report/fill/", {"field": field, "value": value})["correct"])
        self.assertEqual(self.post("/env/defensive/api/report/submit/")["id"], "SEC-2026-341")
        r = self.answer(5, "SEC-2026-341")
        self.assertTrue(r["correct"])
        self.assertEqual(r["progress"]["percent"], 100)
        self.assertTrue(LabProgress.objects.get(lab__slug=self.slug).best_seconds is not None)
