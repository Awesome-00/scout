import unittest
from unittest.mock import patch

from scout import fetch


class FetchGreenhouseTests(unittest.TestCase):
    def test_decodes_html_and_ignores_attributes(self) -> None:
        payload = {
            "jobs": [
                {
                    "title": "  Software Engineer Intern  ",
                    "absolute_url": "https://boards.greenhouse.io/acme/jobs/1",
                    "location": {"name": "Remote"},
                    "content": (
                        "&lt;p&gt;Use &lt;strong&gt;Python&lt;/strong&gt; &amp; "
                        "C++20.&lt;/p&gt;&lt;a href=&quot;https://example.com/remote-policy&quot;&gt;"
                        "Benefits&lt;/a&gt;"
                    ),
                }
            ]
        }
        with patch.object(fetch, "fetch_json", return_value=payload) as mock_get:
            jobs = fetch.fetch_greenhouse("my board/1", "Acme")

        self.assertIn("my%20board%2F1", mock_get.call_args.args[0])
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0].title, "Software Engineer Intern")
        self.assertEqual(jobs[0].location, "Remote")
        self.assertNotIn("&lt;", jobs[0].description)
        self.assertNotIn("remote-policy", jobs[0].description)
        self.assertIn("Python & C++20", jobs[0].description)

    def test_handles_null_jobs_and_malformed_items(self) -> None:
        with patch.object(fetch, "fetch_json", return_value={"jobs": None}):
            self.assertEqual(fetch.fetch_greenhouse("acme", "Acme"), [])

        payload = {
            "jobs": [
                "not-a-dict",
                {"title": "Missing URL"},
                {"absolute_url": "https://example.com/2"},
                {
                    "title": "Valid Intern",
                    "absolute_url": "https://example.com/3",
                    "location": {"name": None},
                    "content": None,
                },
            ]
        }
        with patch.object(fetch, "fetch_json", return_value=payload):
            jobs = fetch.fetch_greenhouse("acme", "Acme")

        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0].title, "Valid Intern")
        self.assertEqual(jobs[0].location, "")
        self.assertEqual(jobs[0].description, "")


class FetchLeverTests(unittest.TestCase):
    def test_preserves_plain_text_and_includes_lists_and_additional(self) -> None:
        payload = [
            {
                "text": "Backend Intern",
                "hostedUrl": "https://jobs.lever.co/acme/1",
                "categories": {"location": "Remote"},
                "descriptionPlain": "Work with std::vector<T> and <2 years preferred.",
                "lists": [
                    {
                        "text": "Requirements",
                        "content": "<ul><li>Python</li><li>PostgreSQL</li></ul>",
                    }
                ],
                "additionalPlain": "Stipend provided.",
            }
        ]
        with patch.object(fetch, "fetch_json", return_value=payload) as mock_get:
            jobs = fetch.fetch_lever("acme/team", "Acme")

        self.assertIn("acme%2Fteam", mock_get.call_args.args[0])
        self.assertEqual(len(jobs), 1)
        desc = jobs[0].description
        self.assertIn("std::vector<T>", desc)
        self.assertIn("<2 years", desc)
        self.assertIn("Requirements Python PostgreSQL", desc)
        self.assertIn("Stipend provided.", desc)

    def test_handles_malformed_items_and_null_location(self) -> None:
        payload = [
            None,
            {"text": "Missing URL"},
            {"hostedUrl": "https://jobs.lever.co/acme/2"},
            {
                "text": "Data Intern",
                "hostedUrl": "https://jobs.lever.co/acme/3",
                "categories": {"location": None},
                "descriptionPlain": "",
                "lists": "invalid",
            },
        ]
        with patch.object(fetch, "fetch_json", return_value=payload):
            jobs = fetch.fetch_lever("acme", "Acme")

        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0].title, "Data Intern")
        self.assertEqual(jobs[0].location, "")


if __name__ == "__main__":
    unittest.main()
