from unittest import TestCase
from unittest.mock import patch
import submit
import evaluate
import agent


class PipelineTests(TestCase):
    def test_assisted_excluded(self):
        item = {"task_id": "a", "question": "example"}
        with patch("submit.record", return_value={"mode": "assisted", "answer": "42"}):
            with self.assertRaises(ValueError):
                submit.candidates([item])

    def test_missing_and_media(self):
        self.assertEqual(evaluate.status(dict(question="x", file_name="x.png")), "Media skipped")
        self.assertEqual(evaluate.status(dict(question="x", file_name="absent.xlsx")), "File missing")

    @patch("agent.requests.get")
    def test_dated_wiki(self, get):
        get.return_value.json.return_value = {"query":{"pages":{"1":{"revisions":[
            {"revid":123, "*":"==History==\nold\n===Studio albums===\nnew"}]}}}}
        hits = agent.wiki("Example", "studio albums in 2022 version")
        self.assertTrue(hits[0]["body"].startswith("===Studio"))
        self.assertEqual(get.call_args.kwargs["params"]["rvstart"], "2022-12-31T23:59:59Z")

    @patch("submit.requests.post")
    @patch("sys.argv", ["submit.py"])
    @patch("builtins.print")
    def test_preview(self, output, post):
        submit.main()
        post.assert_not_called()

    @patch.dict("os.environ", GROQ_API_KEY="mock")
    @patch("agent.requests.post")
    def test_no_source_no_factual_answer(self, post):
        post.return_value.json.return_value = {"choices":[{"message":{"content":"guess"}}]}
        self.assertEqual(agent.solve({"question":"Who won in 2004?"}), "UNKNOWN")

    @patch.dict("os.environ", GROQ_API_KEY="mock")
    @patch("agent.research", return_value=[{"title":"primary source"}])
    @patch("agent.requests.post")
    def test_fact_with_trace(self, post, research):
        post.return_value.json.side_effect = [
            {"choices":[{"message":{"content":value}}]} for value in ("SEARCH event", "Alex")]
        trace = []
        self.assertEqual(agent.solve({"question":"Who won in 2004?"}, trace=trace), "Alex")
        self.assertEqual(trace[0]["sources"], research.return_value)

    def test_format_review(self):
        row = evaluate.validate(dict(answer="The award is ABC123.", question="What award number?"))
        self.assertEqual(row["status"], "Format review")
        self.assertFalse(row["answer"])
