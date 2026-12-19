import json, os, sys, unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import handler, store_redis  # noqa: E402

ENV = {"KV_REST_API_URL": "https://fake.upstash.io", "KV_REST_API_TOKEN": "t"}


def call(body, **ev):
    r = handler.lambda_handler({"httpMethod": "POST", "path": "/confirm", "body": json.dumps(body), **ev})
    return r["statusCode"], json.loads(r["body"])


class FakeRedis:
    """Stands in for Upstash: SET key val NX EX n -> OK once, then null."""
    def __init__(self): self.keys, self.sent = set(), []
    def __call__(self, cmd):
        self.sent.append(cmd)
        if cmd[1] in self.keys: return {"result": None}
        self.keys.add(cmd[1]); return {"result": "OK"}


class TestRedisStore(unittest.TestCase):
    def setUp(self):
        handler._confirmed.clear()
        p = mock.patch.dict(os.environ, ENV); p.start(); self.addCleanup(p.stop)
        os.environ.pop("ALERTS_TABLE", None)
        self.fake = FakeRedis()
        q = mock.patch.object(store_redis, "_post", self.fake); q.start(); self.addCleanup(q.stop)

    def test_200_then_409_with_redis_label(self):
        t = {"ticket_id": "JR-A-2026-12-18", "role": "manager"}
        s, b = call(t)
        self.assertEqual((s, b["store"], b["status"]), (200, "redis (hosted demo)", "CONFIRMED"))
        s, b = call(t)
        self.assertEqual((s, b["store"]), (409, "redis (hosted demo)"))
        self.assertEqual(self.fake.sent[0], ["SET", "ticket:JR-A-2026-12-18", "CONFIRMED", "NX", "EX", "1800"])

    def test_resident_denied_before_write(self):
        s, _ = call({"ticket_id": "JR-A-2026-12-18", "role": "resident"})
        self.assertEqual(s, 403); self.assertEqual(self.fake.sent, [])

    def test_bad_ticket_id_400_on_every_store(self):
        for bad in ("JR-1", "../x", "JR-A-2026-12-18\n", "JR-a-2026-12-18", 5):
            self.assertEqual(call({"ticket_id": bad, "role": "manager"})[0], 400, bad)
        self.assertEqual(self.fake.sent, [])
        with mock.patch.dict(os.environ, {"ALERTS_TABLE": "Alerts"}):  # guard runs before DynamoDB
            self.assertEqual(call({"ticket_id": "bad", "role": "manager"})[0], 400)

    def test_body_over_100kb_rejected(self):
        r = handler.lambda_handler({"httpMethod": "POST", "path": "/confirm", "body": "x" * 100_001})
        self.assertEqual(r["statusCode"], 413)


class TestStoreSelection(unittest.TestCase):
    def run_confirm(self, env):
        with mock.patch.dict(os.environ, env, clear=True), \
             mock.patch.object(store_redis, "_post", FakeRedis()):
            handler._confirmed.clear()
            return call({"ticket_id": "JR-B-2026-12-18", "role": "manager"})[1]["store"]

    def test_memory_when_nothing_set(self):
        self.assertEqual(self.run_confirm({}), "memory-fallback")

    def test_redis_when_kv_set(self):
        self.assertEqual(self.run_confirm(ENV), "redis (hosted demo)")

    def test_partial_kv_falls_back_to_memory(self):
        self.assertEqual(self.run_confirm({"KV_REST_API_URL": "https://x"}), "memory-fallback")

    def test_dynamodb_wins_over_redis(self):
        fake_boto, fake_exc = mock.MagicMock(), mock.MagicMock()
        with mock.patch.dict(sys.modules, {"boto3": fake_boto, "botocore": fake_exc,
                                           "botocore.exceptions": fake_exc}):
            store = self.run_confirm({**ENV, "ALERTS_TABLE": "Alerts"})
        self.assertEqual(store, "dynamodb")


if __name__ == "__main__":
    unittest.main()
