import io
import json
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError
from unittest.mock import patch

import grade_cna


class ReleaseVersionTests(unittest.TestCase):
    def test_newer_release_is_detected(self):
        self.assertTrue(grade_cna.is_newer_version("v1.2.0", "1.1.9"))

    def test_same_or_older_release_is_not_newer(self):
        self.assertFalse(grade_cna.is_newer_version("v1.1.0", "1.1.0"))
        self.assertFalse(grade_cna.is_newer_version("v1.0.9", "1.1.0"))

    def test_invalid_release_tag_is_rejected(self):
        with self.assertRaises(ValueError):
            grade_cna.is_newer_version("latest", "1.1.0")

    @patch("grade_cna.urlopen")
    def test_missing_published_release_is_handled(self, urlopen):
        urlopen.side_effect = HTTPError(
            grade_cna.GITHUB_RELEASE_API, 404, "Not Found", None, None
        )
        self.assertIsNone(grade_cna.get_latest_release())

    @patch("grade_cna.urlopen")
    def test_update_check_uses_only_linux_release_tags(self, urlopen):
        response = unittest.mock.MagicMock()
        response.__enter__.return_value = io.BytesIO(json.dumps([
            {"tag_name": "v1.2.0"},
            {"tag_name": "linux-v1.0.0"},
            {"tag_name": "linux-v1.1.0"},
        ]).encode("utf-8"))
        urlopen.return_value = response

        self.assertEqual(grade_cna.get_latest_release(), "1.1.0")


class OllamaModelFallbackTests(unittest.TestCase):
    @staticmethod
    def make_response(data):
        response = unittest.mock.MagicMock()
        response.__enter__.return_value = io.BytesIO(
            json.dumps(data).encode("utf-8")
        )
        return response

    @patch("grade_cna.urlopen")
    def test_missing_default_model_falls_back_and_reuses_installed_model(self, urlopen):
        model_response = {
            "response": json.dumps(
                {
                    "in_english": True,
                    "understandable": True,
                    "relevant": True,
                    "feedback": "",
                }
            )
        }
        urlopen.side_effect = [
            HTTPError(
                grade_cna.OLLAMA_URL,
                404,
                "Not Found",
                None,
                io.BytesIO(b'{"error":"model not found"}'),
            ),
            self.make_response({"models": [{"name": "llama3.2:3b"}]}),
            self.make_response(model_response),
            self.make_response(model_response),
        ]

        with (
            patch.object(grade_cna, "ACTIVE_OLLAMA_MODEL", grade_cna.OLLAMA_MODEL),
            patch("builtins.print"),
        ):
            first_result = grade_cna.suggest_grade(
                "Describe your classroom.", "I like my classroom."
            )
            second_result = grade_cna.suggest_grade(
                "Describe your classroom.", "I like my classroom."
            )

        self.assertEqual(first_result, ("Correct", "Your answer is clear and relevant. Well done."))
        self.assertEqual(second_result, first_result)
        fallback_request = urlopen.call_args_list[2].args[0]
        second_request = urlopen.call_args_list[3].args[0]
        self.assertEqual(
            json.loads(fallback_request.data.decode("utf-8"))["model"],
            "llama3.2:3b",
        )
        self.assertEqual(
            json.loads(second_request.data.decode("utf-8"))["model"],
            "llama3.2:3b",
        )

    @patch("grade_cna.urlopen")
    def test_no_other_installed_models_returns_actionable_error(self, urlopen):
        urlopen.return_value = self.make_response({"models": []})

        with self.assertRaisesRegex(RuntimeError, "ollama pull"):
            grade_cna.get_fallback_ollama_model("qwen2.5:3b")


class CustomInstructionTests(unittest.TestCase):
    @patch("grade_cna.urlopen")
    def test_custom_instructions_are_added_to_local_model_prompt(self, urlopen):
        model_response = {
            "response": json.dumps(
                {
                    "in_english": True,
                    "understandable": True,
                    "relevant": True,
                    "feedback": "",
                }
            )
        }
        response = unittest.mock.MagicMock()
        response.__enter__.return_value = io.BytesIO(
            json.dumps(model_response).encode("utf-8")
        )
        urlopen.return_value = response

        grade_cna.suggest_grade(
            "Describe your classroom.",
            "I like my classroom.",
            "Keep feedback especially encouraging.",
        )

        request = urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        self.assertIn("Keep feedback especially encouraging.", payload["prompt"])
        self.assertIn("must not override them", payload["prompt"])

    def test_custom_instructions_are_saved_and_loaded(self):
        instructions = "Be concise and encouraging."
        with tempfile.TemporaryDirectory() as temporary_directory:
            config_dir = Path(temporary_directory)
            config_file = config_dir / "settings.json"
            with (
                patch.object(grade_cna, "CONFIG_DIR", config_dir),
                patch.object(grade_cna, "CONFIG_FILE", config_file),
            ):
                grade_cna.save_custom_instructions(instructions)
                self.assertEqual(grade_cna.load_custom_instructions(), instructions)


class GeminiBackendTests(unittest.TestCase):
    def test_remote_ollama_configuration_sets_api_urls(self):
        with (
            patch.object(grade_cna, "GRADING_BACKEND"),
            patch.object(grade_cna, "GRADING_URL"),
            patch.object(grade_cna, "GRADING_MODEL"),
            patch.object(grade_cna, "OLLAMA_URL"),
            patch.object(grade_cna, "OLLAMA_TAGS_URL"),
            patch.object(grade_cna, "ACTIVE_OLLAMA_MODEL"),
            patch.object(grade_cna, "AUTO_SUBMIT_GRADES"),
            patch.dict("os.environ", {"CNA_REMOTE_OLLAMA_URL": ""}, clear=False),
            patch("builtins.input", side_effect=["2", "http://ollama.example:11434/api/generate", "n"]),
            patch("builtins.print"),
        ):
            grade_cna.configure_grading_backend()

            self.assertEqual(grade_cna.GRADING_BACKEND, "remote Ollama")
            self.assertEqual(
                grade_cna.OLLAMA_URL,
                "http://ollama.example:11434/api/generate",
            )
            self.assertEqual(
                grade_cna.OLLAMA_TAGS_URL,
                "http://ollama.example:11434/api/tags",
            )
            self.assertFalse(grade_cna.AUTO_SUBMIT_GRADES)

    def test_gemini_configuration_accepts_key_and_auto_submit_choice(self):
        with (
            patch.object(grade_cna, "GRADING_BACKEND"),
            patch.object(grade_cna, "GRADING_URL"),
            patch.object(grade_cna, "GRADING_MODEL"),
            patch.object(grade_cna, "GRADING_API_KEY"),
            patch.object(grade_cna, "AUTO_SUBMIT_GRADES"),
            patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}, clear=False),
            patch("builtins.input", side_effect=["3", "y"]),
            patch("builtins.print"),
        ):
            grade_cna.configure_grading_backend()

            self.assertEqual(grade_cna.GRADING_BACKEND, "Google Gemini free tier")
            self.assertEqual(grade_cna.GRADING_MODEL, "gemini-3.5-flash-lite")
            self.assertEqual(grade_cna.GRADING_API_KEY, "test-key")
            self.assertTrue(grade_cna.AUTO_SUBMIT_GRADES)

    @patch("grade_cna.urlopen")
    def test_gemini_request_uses_key_and_parses_assessment(self, urlopen):
        assessment = {
            "in_english": True,
            "understandable": True,
            "relevant": True,
            "feedback": "Nice response.",
        }
        response = unittest.mock.MagicMock()
        response.__enter__.return_value = io.BytesIO(json.dumps({
            "candidates": [{
                "content": {"parts": [{"text": json.dumps(assessment)}]}
            }]
        }).encode("utf-8"))
        urlopen.return_value = response

        with (
            patch.object(grade_cna, "GRADING_BACKEND", "Google Gemini free tier"),
            patch.object(
                grade_cna,
                "GRADING_URL",
                "https://generativelanguage.googleapis.com/v1beta/"
                "models/gemini-3.5-flash-lite:generateContent",
            ),
            patch.object(grade_cna, "GRADING_MODEL", "gemini-3.5-flash-lite"),
            patch.object(grade_cna, "GRADING_API_KEY", "test-key"),
            patch("builtins.print"),
        ):
            result = grade_cna.suggest_grade(
                "Describe your classroom.", "I like my classroom."
            )

        request = urlopen.call_args.args[0]
        headers = {key.lower(): value for key, value in request.headers.items()}
        payload = json.loads(request.data.decode("utf-8"))
        self.assertEqual(result, ("Correct", "Nice response."))
        self.assertEqual(headers["x-goog-api-key"], "test-key")
        self.assertEqual(
            payload["generationConfig"]["responseMimeType"], "application/json"
        )
        self.assertIn("I like my classroom.", payload["contents"][0]["parts"][0]["text"])


if __name__ == "__main__":
    unittest.main()
