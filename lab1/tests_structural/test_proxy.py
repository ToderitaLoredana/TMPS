"""Behavioral tests for the protected QuizRunner Proxy."""

import unittest

from quiz_trainer.access import AuthorizedQuizProxy, RoleAccessPolicy
from quiz_trainer.models import QuizResult
from quiz_trainer.session import QuizRunner


class CountingRunner(QuizRunner):
    """Small real subject whose execution is observable to the test."""

    def __init__(self, result: QuizResult) -> None:
        self.result = result
        self.run_count = 0

    def run(self) -> QuizResult:
        self.run_count += 1
        return self.result


class AuthorizedQuizProxyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.result = QuizResult(())
        self.subject = CountingRunner(self.result)
        self.policy = RoleAccessPolicy({"student", "teacher"})

    def test_authorized_call_returns_the_real_subject_result_unchanged(self) -> None:
        proxy: QuizRunner = AuthorizedQuizProxy(
            subject=self.subject,
            policy=self.policy,
            role="student",
        )

        returned = proxy.run()

        self.assertIs(returned, self.result)
        self.assertEqual(self.subject.run_count, 1)

    def test_unauthorized_call_is_blocked_before_the_subject_runs(self) -> None:
        proxy: QuizRunner = AuthorizedQuizProxy(
            subject=self.subject,
            policy=self.policy,
            role="guest",
        )

        with self.assertRaisesRegex(PermissionError, "guest"):
            proxy.run()

        self.assertEqual(self.subject.run_count, 0)

    def test_role_policy_copies_the_input_roles(self) -> None:
        mutable_roles = {"student"}
        policy = RoleAccessPolicy(mutable_roles)
        mutable_roles.clear()

        self.assertTrue(policy.allows("student"))


if __name__ == "__main__":
    unittest.main()
