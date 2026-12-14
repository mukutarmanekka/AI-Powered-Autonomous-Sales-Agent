import unittest
from app.core.config import settings
from app.services.knowledge_base import ProductKnowledgeBase

class KnowledgeBaseTests(unittest.TestCase):
    def test_faiss_index_builds_and_returns_source_backed_results(self):
        previous_key = settings.openai_api_key
        settings.openai_api_key = ""
        try:
            knowledge = ProductKnowledgeBase()
            results = knowledge.search("Zoho CRM enterprise AI sandbox", 3)
            self.assertEqual(len(results), 3)
            self.assertEqual(knowledge.index.ntotal, 5)
            self.assertEqual(knowledge.mode, "deterministic_token_hash_fallback")
            self.assertTrue(all(item["source"].startswith("https://www.zoho.com/") for item in results))
        finally:
            settings.openai_api_key = previous_key

if __name__ == "__main__":
    unittest.main()
