import unittest

from scout.fetch import Job
from scout.match import (
    KNOWN_SKILLS,
    disqualify_reason,
    extract_skills,
    has_word,
    match_jobs,
    years_required,
)


class SkillExtractionTests(unittest.TestCase):
    def test_aliases_deduplicate(self) -> None:
        skills = extract_skills(
            "Postgres (PostgreSQL), Kubernetes (k8s), Node.js / NodeJS, NextJS",
            KNOWN_SKILLS,
        )
        self.assertEqual(skills, {"postgres", "kubernetes", "node.js", "next.js"})

    def test_react_native_does_not_double_count_react(self) -> None:
        self.assertEqual(extract_skills("Looking for React Native", KNOWN_SKILLS), {"react native"})
        self.assertEqual(
            extract_skills("Looking for React and React Native", KNOWN_SKILLS),
            {"react", "react native"},
        )

    def test_cpp_versions_and_dotted_terms(self) -> None:
        self.assertTrue(has_word("experience with c++20", "c++"))
        self.assertTrue(has_word("experience with c++17", "c++"))
        self.assertTrue(has_word("experience with .net", ".net"))
        self.assertFalse(has_word("visit example.net", ".net"))
        self.assertFalse(has_word("experience with c.m.s. platforms", "m.s."))

    def test_case_insensitive_known_skills_and_common_word_safety(self) -> None:
        self.assertEqual(extract_skills("Python and PostgreSQL", {"Python", "PostgreSQL"}), {"python", "postgres"})
        self.assertEqual(extract_skills("We go above and beyond in Spring 2027", KNOWN_SKILLS), set())


class DisqualificationTests(unittest.TestCase):
    def test_internship_in_description_is_allowed(self) -> None:
        job = Job("Software Developer", "Acme", "Remote", "u1", "Summer internship using Python and SQL.")
        self.assertIsNone(disqualify_reason(job, {"python", "sql"}, {"python", "sql"}))

    def test_non_internship_disqualified(self) -> None:
        senior = Job("Senior Staff Engineer", "Acme", "Remote", "u1", "Python and SQL. Mentor our summer intern.")
        sales = Job("Sales Rep", "Acme", "Remote", "u2", "Not an intern. Base salary.")
        self.assertEqual(disqualify_reason(senior, {"python", "sql"}, {"python", "sql"}), "not an internship")
        self.assertEqual(disqualify_reason(sales, set(), {"python"}), "not an internship")

    def test_masters_check_allows_bachelors_or_masters_and_cms(self) -> None:
        both = Job("SWE Intern", "Acme", "Remote", "u1", "Pursuing a Bachelor's or Master's degree in CS.")
        cms = Job("SWE Intern", "Acme", "Remote", "u2", "Work on C.M.S. platforms with Python.")
        req = Job("SWE Intern", "Acme", "Remote", "u3", "Master's degree required.")
        req2 = Job("SWE Intern", "Acme", "Remote", "u4", "Only open to Master's students.")
        req3 = Job("SWE Intern", "Acme", "Remote", "u5", "Requires a Master's.")
        self.assertIsNone(disqualify_reason(both, {"python"}, {"python"}))
        self.assertIsNone(disqualify_reason(cms, {"python"}, {"python"}))
        self.assertEqual(disqualify_reason(req, {"python"}, {"python"}), "requires masters")
        self.assertEqual(disqualify_reason(req2, {"python"}, {"python"}), "requires masters")
        self.assertEqual(disqualify_reason(req3, {"python"}, {"python"}), "requires masters")

    def test_years_required_ranges_blurbs_and_apostrophes(self) -> None:
        self.assertEqual(years_required("0-2 years of experience"), 0)
        self.assertEqual(years_required("1-2 years of experience"), 1)
        self.assertEqual(years_required("founded by engineers with 15+ years of experience"), 0)
        self.assertEqual(years_required("no 2 years of experience required"), 0)
        self.assertEqual(years_required("2+ years' experience"), 2)
        self.assertEqual(years_required("3+ years of professional experience"), 3)

    def test_negated_onsite_not_disqualified(self) -> None:
        job = Job("SWE Intern", "Acme", "SF", "u1", "Not an on-site role. Python.")
        self.assertIsNone(disqualify_reason(job, {"python"}, {"python"}))


class RankingTests(unittest.TestCase):
    def test_small_denominator_job_ranks_below_strong_multi_skill_match(self) -> None:
        sparse = Job(
            "SWE Intern",
            "SparseCo",
            "Remote",
            "u1",
            "Work with remote teams. Compensation TBD. Python.",
        )
        strong = Job(
            "SWE Intern",
            "StrongCo",
            "Remote",
            "u2",
            "Python, SQL, Docker, Git, AWS, Linux, Redis, Postgres.",
        )
        user = {"python", "sql", "docker", "git", "aws", "linux"}
        results = match_jobs([sparse, strong], user)
        self.assertEqual([r.job.company for r in results], ["StrongCo", "SparseCo"])
        self.assertTrue(any("low confidence" in reason for reason in results[1].reasons))

    def test_negated_remote_and_paid_time_off_do_not_boost_score(self) -> None:
        job = Job(
            "SWE Intern",
            "Acme",
            "Austin",
            "u1",
            "Not a remote role. Paid time off included. Python, SQL, Docker, Git.",
        )
        results = match_jobs([job], {"python", "sql", "docker", "git"})
        self.assertEqual(len(results), 1)
        self.assertFalse(any("remote" in r for r in results[0].reasons))
        self.assertFalse(any("paid" in r for r in results[0].reasons))

    def test_min_score_filters_negative_jobs_and_ties_break_deterministically(self) -> None:
        low = Job("SWE Intern", "ZeroCo", "Austin", "u1", "No tech listed here.")
        a = Job("SWE Intern", "Alpha", "Remote", "u2", "Python, SQL, Docker.")
        b = Job("SWE Intern", "Beta", "Remote", "u3", "Python, SQL, Docker.")
        results = match_jobs([low, b, a], {"python", "sql", "docker"})
        self.assertEqual([r.job.company for r in results], ["Alpha", "Beta"])


if __name__ == "__main__":
    unittest.main()
