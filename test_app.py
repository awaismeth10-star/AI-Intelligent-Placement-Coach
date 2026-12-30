import unittest, tempfile, os
import app as placement_app

class PlacementCoachTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(delete=False)
        self.tmp.close()
        placement_app.DB_PATH = self.tmp.name
        placement_app.init_db()
        placement_app.app.config["TESTING"] = True
        self.client = placement_app.app.test_client()

    def tearDown(self):
        try: os.unlink(self.tmp.name)
        except OSError: pass

    def test_demo_login_and_dashboard(self):
        response = self.client.post("/login", data={"email":"demo@placementcoach.ai","password":"Demo@123"}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Your resume library", response.data)

    def test_registration_and_multiple_resumes(self):
        response = self.client.post("/register", data={"name":"Test Student","email":"student@example.com","password":"Password123","college":"Test College","branch":"ISE","semester":"5th"}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        for n in range(2):
            response = self.client.post("/resume/new", data={"title":f"Resume {n}","full_name":"Test Student","email":"student@example.com","role":"Developer","summary":"Test summary","template":"modern"}, follow_redirects=True)
            self.assertEqual(response.status_code, 200)
        response = self.client.get("/resumes")
        self.assertIn(b"Resume 0", response.data)
        self.assertIn(b"Resume 1", response.data)

if __name__ == "__main__":
    unittest.main()
