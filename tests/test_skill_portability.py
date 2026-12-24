from __future__ import annotations

import pathlib
import re
import unittest


ROOT = pathlib.Path(__file__).resolve().parent.parent


class SkillPortabilityTest(unittest.TestCase):
    def test_skills_do_not_assume_one_application_stack(self) -> None:
        forbidden = (
            "internal/apicontract/routes.go",
            "make api-contract",
            "make test-frontend",
            "go vet ./...",
            "go test ./...",
            "frontend/src/",
            "Pinia stores",
            "per-task directory storage",
            "make test",
            "make build",
            "wallfacer is the reference implementation",
            "WALLFACER_DRIFT_TESTER",
            # One repository's files and README shapes, taken for everyone's.
            "01-sandbox-backends.md",
            "Milestones table",
            "Status Quo section",
            # A board field that one task server removed.
            "`goal` = the title",
        )

        for path in (ROOT / "plugins").glob("*/skills/*/SKILL.md"):
            text = path.read_text()
            for phrase in forbidden:
                with self.subTest(skill=path.parent.name, phrase=phrase):
                    self.assertNotIn(phrase, text)

    def test_skills_do_not_make_existing_code_the_standard(self) -> None:
        """An agent told to preserve patterns copies the weak ones too.

        Existing code shows what is there. How new code should look comes from
        the repository's written rules, so no skill may order a copy of the
        surrounding code as it is.
        """
        copy_order = re.compile(
            r"(follow|preserve|match|mirror)\s+(the\s+)?(existing|surrounding)"
            r"\s+(code\s+)?(patterns?|code|style)",
            re.IGNORECASE,
        )

        for path in (ROOT / "plugins").glob("*/skills/*/SKILL.md"):
            with self.subTest(skill=path.parent.name):
                self.assertIsNone(copy_order.search(path.read_text()))

    def test_skills_name_no_sibling_checkout(self) -> None:
        """Skill bodies ship to every user, so an example path must be generic.

        A relative path into a named sibling checkout resolves only on the
        machine it was written on, and it publishes that checkout's name. A
        bare `../` used to describe where sibling repositories live is fine;
        `../<name>/` is not.
        """
        named_sibling = re.compile(r"\.\./[A-Za-z0-9_.-]+/")

        for path in (ROOT / "plugins").glob("*/skills/*/SKILL.md"):
            with self.subTest(skill=path.parent.name):
                found = named_sibling.findall(path.read_text())
                self.assertEqual([], found)

    def test_spec_template_does_not_hardcode_an_author(self) -> None:
        """The frontmatter template is copied verbatim into a user's spec.

        A literal maintainer handle here stamps that name onto every spec the
        skill creates in someone else's repository.
        """
        for path in (ROOT / "plugins").glob("*/skills/*/SKILL.md"):
            with self.subTest(skill=path.parent.name):
                self.assertNotIn("author: changkun", path.read_text())

    def test_release_skill_keeps_its_two_guarantees(self) -> None:
        """The whole point of the skill is prose an edit could quietly drop.

        Both guarantees are checked by the phrase that implements them: the CI
        gate must query one commit rather than a branch, must not accept a run
        that is still going, and the release must be verified against what is
        actually live afterwards.
        """
        skill = (ROOT / "plugins/ci/skills/tag-and-release/SKILL.md").read_text()

        for phrase in (
            "gh run list --commit",  # green on this commit, not on the branch
            "in_progress",  # a pending run is not a green run
            "gh run watch",  # wait for the release run rather than assuming
            "gh release view",  # the release object exists
            "version",  # what is live reports the tag just pushed
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)


if __name__ == "__main__":
    unittest.main()
