import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from src.database import DatabaseRepository

import requests

from src.parser import ForumParser
from src.comment_dataclass import Comment


FIXTURE_PATH = Path("tests/fixtures/habr_page.html")


def _fake_response(html: str) -> MagicMock:
    resp = MagicMock(spec=requests.Response)
    resp.text = html
    resp.raise_for_status.return_value = None
    return resp

class TestParser(unittest.TestCase):
    def setUp(self):
        self.parser = ForumParser()
        if not FIXTURE_PATH.exists():
            self.skipTest(f"Нет фикстуры {FIXTURE_PATH}. ")
        self.html = FIXTURE_PATH.read_text(encoding="utf-8")

    @patch("src.parser.requests.get")
    def test_parse_page_extracts_comments(self, mock_get):
        mock_get.return_value = _fake_response(self.html)
        comments = self.parser.parse_page("http://example.com/thread")
        self.assertGreater(len(comments), 0, "Должна быть хотя бы одна запись")
        first = comments[0]
        self.assertIsInstance(first, Comment)
        self.assertIsInstance(first.id, int)
        self.assertIsInstance(first.name, str)
        self.assertTrue(len(first.name) > 0, "Имя автора не пустое")
        self.assertIsInstance(first.message, str)
        self.assertTrue(len(first.message) > 0, "Сообщение не пустое")

    @patch("src.parser.requests.get")
    def test_parse_page_http_error_returns_empty_list(self, mock_get):
        mock_resp = MagicMock(spec=requests.Response)
        mock_resp.raise_for_status.side_effect = requests.exceptions.HTTPError("404")
        mock_get.return_value = mock_resp
        result = self.parser.parse_page("http://example.com/missing")
        self.assertEqual(result, [])

class TestParserWithDatabase(unittest.TestCase):
    def setUp(self):
        self.parser = ForumParser()
        self.repo = DatabaseRepository(":memory:")
        if not FIXTURE_PATH.exists():
            self.skipTest(f"Нет фикстуры {FIXTURE_PATH}.")
        self.html = FIXTURE_PATH.read_text(encoding="utf-8")
    def tearDown(self):
        self.repo.close()

    @patch("src.parser.requests.get")
    def test_parse_and_save_to_db(self, mock_get):
        mock_get.return_value = _fake_response(self.html)
        comments = self.parser.parse_page("http://example.com/thread")
        saved = self.parser.save_to_db(comments, self.repo)
        self.assertEqual(saved, len(comments))
        if comments:
            row = self.repo.get_by_id(comments[0].id)
            self.assertIsNotNone(row)
            self.assertEqual(row.name, comments[0].name)