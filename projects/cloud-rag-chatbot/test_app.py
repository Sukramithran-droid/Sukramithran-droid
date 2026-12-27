import io
import sys
import unittest

sys.path.insert(0, "src")
from app import answer, handler, retrieve


class FakeS3:
    def get_paginator(self, name):
        return self

    def paginate(self, **kwargs):
        return [{"Contents": [{"Key": "pets.txt"}]}]

    def get_object(self, **kwargs):
        return {"Body": io.BytesIO(b"Dogs need daily walks.")}


class FakeBedrock:
    def converse(self, **kwargs):
        return {"output": {"message": {"content": [{"text": "Daily [pets.txt]"}]}}}


class TestChatbot(unittest.TestCase):
    def test_answer_has_sources(self):
        result = answer("How often do dogs need walks?", FakeS3(), FakeBedrock(), "b", "m")
        self.assertEqual(result["sources"], ["pets.txt"])

    def test_no_match(self):
        self.assertEqual(retrieve("zebra", [("a.txt", "dogs")]), [])


if __name__ == "__main__":
    unittest.main()
