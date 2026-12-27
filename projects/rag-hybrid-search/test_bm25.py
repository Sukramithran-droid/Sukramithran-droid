import unittest

from bm25 import BM25, fuse


class TestRetrieval(unittest.TestCase):
    def test_keyword_match_ranks_first(self):
        docs = ["cats sleep a lot", "kubernetes scales pods", "python is a language"]
        self.assertEqual(BM25(docs).search("how do pods scale in kubernetes")[0], 1)

    def test_no_match(self):
        self.assertEqual(BM25(["abc"]).search("zzz"), [])

    def test_fusion_prefers_agreement(self):
        self.assertEqual(fuse([[1, 2, 3], [2, 4, 1]])[0], 2)


if __name__ == "__main__":
    unittest.main()
