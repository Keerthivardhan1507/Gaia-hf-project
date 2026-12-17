from unittest import TestCase
from unittest.mock import patch
import agent


class AgentTest(TestCase):
    def test_filter(self):
        self.assertEqual([n for n, q in enumerate(agent.questions(), 1) if not agent.supported(q)],
                         [2, 4, 7, 10, 14])

    @patch.dict("os.environ", GROQ_API_KEY="mock")
    @patch("agent.DDGS")
    @patch("agent.requests.post")
    def test_search(self, post, search):
        post.return_value.json.side_effect = [
            {"choices": [{"message": {"content": value}}]} for value in ("SEARCH example", "42")
        ]
        search.return_value.text.return_value = [{"body": "example"}]
        self.assertEqual(agent.solve({"question": "test"}), "42")
        search.return_value.text.assert_called_once_with("example", max_results=8)

    @patch.dict("os.environ", GROQ_API_KEY="mock")
    @patch("agent.requests.post")
    def test_empty_retry_with_notes(self, post):
        post.return_value.json.side_effect = [
            {"choices": [{"message": {"content": value}}]} for value in (None, "42")
        ]
        self.assertEqual(agent.solve({"question": "test"}, "source data"), "42")
        self.assertIn("source data", post.call_args.kwargs["json"]["messages"][1]["content"])

    @patch.dict("os.environ", GROQ_API_KEY="mock")
    @patch("agent.requests.post")
    def test_empty_limit(self, post):
        post.return_value.json.return_value = {"choices": [{"message": {"content": ""}}]}
        self.assertEqual(agent.solve({"question": "test"}), "UNKNOWN")
        self.assertEqual(post.call_count, 4)

