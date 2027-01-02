import sys
import unittest
from unittest.mock import patch

from scout import cli
from scout.fetch import Job
from scout.match import ScoredJob
from scout.notify import format_digest


def make_scored_job(rank: int = 1) -> ScoredJob:
    job = Job(
        title=f"Software Engineer Intern {rank}",
        company="Acme",
        location="Remote",
        url=f"https://example.com/jobs/{rank}",
    )
    return ScoredJob(
        job=job,
        score=85.0 - rank,
        matched_skills=["python"],
        missing_skills=["docker"],
        reasons=["remote job (+30)"],
    )


class FormatDigestTests(unittest.TestCase):
    def test_empty_results_returns_empty_string(self) -> None:
        self.assertEqual(format_digest([]), "")

    def test_includes_all_job_fields(self) -> None:
        digest = format_digest([make_scored_job(1)], top=5)
        self.assertIn("Found 1 new match.", digest)
        self.assertIn("#1  Software Engineer Intern 1", digest)
        self.assertIn("Acme | Remote", digest)
        self.assertIn("matched: python", digest)
        self.assertIn("missing: docker", digest)
        self.assertIn("- remote job (+30)", digest)
        self.assertIn("https://example.com/jobs/1", digest)

    def test_non_positive_top_returns_empty_string(self) -> None:
        results = [make_scored_job(1)]
        self.assertEqual(format_digest(results, top=0), "")
        self.assertEqual(format_digest(results, top=-1), "")

    def test_truncates_to_top(self) -> None:
        results = [make_scored_job(i) for i in range(1, 5)]
        digest = format_digest(results, top=2)
        self.assertIn("Showing top 2 of 4 matches.", digest)
        self.assertIn("Intern 1", digest)
        self.assertIn("Intern 2", digest)
        self.assertNotIn("Intern 3", digest)


class CliEmailFlowTests(unittest.TestCase):
    def _run_cli(self, argv: list[str]) -> None:
        with patch.object(sys, "argv", argv):
            cli.main()

    def test_empty_results_skips_email_and_marks_seen(self) -> None:
        job = Job("Role", "Acme", "Remote", "https://example.com/1")
        with (
            patch.object(cli, "load_skills", return_value={"python"}),
            patch.object(cli, "load_boards", return_value=[("greenhouse", "acme", "Acme")]),
            patch.object(cli, "fetch_all_jobs", return_value=[job]),
            patch.object(cli, "filter_new_jobs", return_value=[job]),
            patch.object(cli, "match_jobs", return_value=[]),
            patch.object(
                cli,
                "load_email_config",
                return_value={"enabled": True, "verified": True},
            ),
            patch.object(cli, "send_email") as mock_send,
            patch.object(cli, "mark_seen") as mock_mark_seen,
        ):
            self._run_cli(["scout", "run"])
            mock_send.assert_not_called()
            mock_mark_seen.assert_called_once_with([job])

    def test_smtp_failure_does_not_mark_seen(self) -> None:
        sj = make_scored_job(1)
        with (
            patch.object(cli, "load_skills", return_value={"python"}),
            patch.object(cli, "load_boards", return_value=[("greenhouse", "acme", "Acme")]),
            patch.object(cli, "fetch_all_jobs", return_value=[sj.job]),
            patch.object(cli, "filter_new_jobs", return_value=[sj.job]),
            patch.object(cli, "match_jobs", return_value=[sj]),
            patch.object(
                cli,
                "load_email_config",
                return_value={"enabled": True, "verified": True},
            ),
            patch.object(cli, "send_email", side_effect=RuntimeError("SMTP down")),
            patch.object(cli, "mark_seen") as mock_mark_seen,
        ):
            with self.assertRaises(SystemExit) as ctx:
                self._run_cli(["scout", "run"])
            self.assertEqual(ctx.exception.code, 1)
            mock_mark_seen.assert_not_called()

    def test_mail_flag_toggles_on_off_on(self) -> None:
        cfg = {"enabled": False, "verified": False}
        with (
            patch.object(cli, "load_email_config", return_value=cfg),
            patch.object(cli, "save_email_config") as mock_save,
            patch.object(cli, "send_email") as mock_send,
        ):
            # First call: disabled & unverified -> sends test email and enables
            self._run_cli(["scout", "--mail"])
            mock_send.assert_called_once()
            mock_save.assert_called_once_with({"enabled": True, "verified": True})

            # Second call: enabled -> disables without sending email
            mock_send.reset_mock()
            mock_save.reset_mock()
            self._run_cli(["scout", "--mail"])
            mock_send.assert_not_called()
            mock_save.assert_called_once_with({"enabled": False, "verified": True})

            # Third call: disabled & already verified -> re-enables without duplicate test email
            mock_send.reset_mock()
            mock_save.reset_mock()
            self._run_cli(["scout", "--mail"])
            mock_send.assert_not_called()
            mock_save.assert_called_once_with({"enabled": True, "verified": True})

    def test_run_rejects_removed_email_flag(self) -> None:
        with self.assertRaises(SystemExit) as ctx:
            self._run_cli(["scout", "run", "--email"])
        self.assertEqual(ctx.exception.code, 2)

    def test_run_rejects_non_positive_top(self) -> None:
        for bad in ("0", "-1"):
            with self.assertRaises(SystemExit) as ctx:
                self._run_cli(["scout", "run", "--top", bad])
            self.assertEqual(ctx.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
