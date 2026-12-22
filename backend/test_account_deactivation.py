"""账号注销删除与匿名化处理的单测。"""

import asyncio
import os
import unittest
from contextlib import contextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+asyncpg://test:test@localhost:5432/hospital_test",
)
os.environ.setdefault("DATABASE_ENCRYPTION_KEY", "test-account-deletion-key")
os.environ.setdefault("ENCRYPTION_KEY", "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=")
os.environ.setdefault("SECRET_KEY", "test-account-deletion-secret")

import agents
from routers import auth


class _FakeResult:
    def __init__(self, values):
        self._values = list(values)

    def scalars(self):
        return SimpleNamespace(all=lambda: list(self._values))


class _FakeCursor:
    def __init__(self, rows):
        self._rows = rows

    def fetchall(self):
        return self._rows

    def fetchone(self):
        return self._rows[0] if self._rows else None


class _FakeIoTConnection:
    def __init__(self, device_rows, active_counts):
        self.device_rows = device_rows
        self.active_counts = active_counts
        self.statements = []

    def execute(self, sql, params):
        normalized = " ".join(sql.split())
        self.statements.append((normalized, params))
        if normalized.startswith("SELECT DISTINCT device_imei"):
            return _FakeCursor(self.device_rows)
        if normalized.startswith("SELECT COUNT(*)"):
            imei = params[0]
            return _FakeCursor([(self.active_counts.get(imei, 0),)])
        return _FakeCursor([])


class AccountDeactivationTests(unittest.TestCase):
    def test_audit_phone_is_masked_for_deidentification(self):
        self.assertEqual(
            auth._masked_phone_for_audit("+86 139-0000-0000"),
            "139****0000",
        )
        self.assertIsNone(auth._masked_phone_for_audit(""))

    def test_test_account_deactivation_deletes_and_anonymizes_data(self):
        statements = []
        added_users = []

        async def fake_execute(statement, *args, **kwargs):
            statements.append(statement)
            if len(statements) == 1:
                return _FakeResult(["file-1", None, "file-2"])
            return None

        db = SimpleNamespace(
            execute=fake_execute,
            add=added_users.append,
            commit=AsyncMock(),
        )
        user = SimpleNamespace(
            id=42,
            phone="13888888888",
            phone_hash="old-phone-hash",
            hashed_password="old-password-hash",
            display_name="张三",
            avatar_key="avatar-key",
            is_active=True,
            deactivated_at=None,
        )

        with (
            patch.object(auth, "_cleanup_user_iot_data", AsyncMock()) as cleanup,
            patch.object(
                auth,
                "_delete_remote_uploaded_files",
                AsyncMock(),
            ) as remote_cleanup,
            patch.object(
                auth.auth_cache,
                "blacklist_token",
                AsyncMock(),
            ) as blacklist_token,
        ):
            result = asyncio.run(
                auth.deactivate_current_user(
                    token="token",
                    db=db,
                    current_user=user,
                )
            )

        self.assertEqual(result["message"], "Account deactivated successfully")
        self.assertEqual(len(statements), 9)
        expected_statements = [
            "DELETE FROM ai_feedbacks",
            "DELETE FROM chat_uploaded_files",
            "DELETE FROM consultation_records",
            "DELETE FROM patient_profiles",
            "DELETE FROM ai_safety_events",
            "DELETE FROM chat_sessions",
            "UPDATE audit_logs",
            "UPDATE audit_logs",
        ]
        for statement, expected in zip(statements[1:], expected_statements):
            self.assertIn(expected, str(statement))
        actor_log_update = str(statements[7])
        self.assertIn("actor_phone_masked", actor_log_update)
        self.assertIn("actor_user_id", actor_log_update)

        cleanup.assert_awaited_once_with(42)
        db.commit.assert_awaited_once()
        blacklist_token.assert_awaited_once_with(
            "token",
            auth.TOKEN_BLACKLIST_TTL_SECONDS,
        )
        remote_cleanup.assert_awaited_once_with(["file-1", "file-2"])
        self.assertEqual(added_users, [user])

        self.assertTrue(user.phone.startswith("deleted:42:"))
        self.assertNotIn("13888888888", user.phone)
        self.assertIsNone(user.phone_hash)
        self.assertIsNone(user.hashed_password)
        self.assertIsNone(user.display_name)
        self.assertIsNone(user.avatar_key)
        self.assertFalse(user.is_active)
        self.assertIsNotNone(user.deactivated_at)

    def test_remote_cleanup_failure_does_not_block_local_deactivation(self):
        with patch(
            "agents.delete_uploaded_files",
            AsyncMock(side_effect=RuntimeError("remote failure")),
        ):
            asyncio.run(auth._delete_remote_uploaded_files(["file-1"]))

    def test_agents_delete_uploaded_files_is_best_effort(self):
        deleted = []

        class FakeFiles:
            async def delete(self, file_id, timeout=None):
                if file_id == "bad":
                    raise RuntimeError("remote failure")
                deleted.append((file_id, timeout))

        fake_client = SimpleNamespace(files=FakeFiles())
        with patch.object(agents, "client", fake_client):
            asyncio.run(
                agents.delete_uploaded_files(["a", "a", "bad", "b", ""])
            )

        self.assertEqual(deleted, [("a", 10.0), ("b", 10.0)])

    def test_iot_cleanup_preserves_shared_device_data(self):
        connection = _FakeIoTConnection(
            device_rows=[("imei-shared",), ("imei-solo",)],
            active_counts={"imei-shared": 1, "imei-solo": 0},
        )

        @contextmanager
        def fake_get_connection():
            yield connection

        with patch(
            "iot_subscription.database.get_connection",
            fake_get_connection,
        ):
            asyncio.run(auth._cleanup_user_iot_data(42))

        deleted_device_imeis = [
            params[0]
            for sql, params in connection.statements
            if sql == "DELETE FROM iot_devices WHERE imei = %s"
        ]
        self.assertEqual(deleted_device_imeis, ["imei-solo"])

        shared_device_deletes = [
            sql
            for sql, params in connection.statements
            if params == ("imei-shared",) and sql.startswith("DELETE FROM iot_")
        ]
        self.assertEqual(shared_device_deletes, [])

        solo_device_deletes = [
            sql
            for sql, params in connection.statements
            if params == ("imei-solo",) and sql.startswith("DELETE FROM iot_")
        ]
        self.assertEqual(len(solo_device_deletes), 11)
        self.assertIn(
            "DELETE FROM iot_user_devices WHERE device_imei = %s",
            solo_device_deletes,
        )


if __name__ == "__main__":
    unittest.main()
