import unittest
from app.services.knowledge_base import ProductKnowledgeBase

class KnowledgeBaseTests(unittest.TestCase):
    def test_faiss_index_builds_and_returns_source_backed_results(self):
        knowledge = ProductKnowledgeBase()
        results = knowledge.search("Zoho CRM enterprise AI sandbox", 3)
        self.assertEqual(len(results), 3)
        self.assertEqual(knowledge.index.ntotal, 5)
        self.assertEqual(knowledge.mode, "deterministic_token_hash")
        self.assertTrue(all(item["source"].startswith("https://www.zoho.com/") for item in results))

if __name__ == "__main__":
    unittest.main()
