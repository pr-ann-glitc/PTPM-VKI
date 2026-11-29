import unittest

from src.comment_dataclass import Comment
from src.database import DatabaseRepository


class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.repository = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repository.close()


    def test_add_success(self):
        self.assertTrue(self.repository.add(213, 'name1', 'message1'))
    def test_add_failure_name_none(self):
        self.assertFalse(self.repository.add(213, '', 'message1'))
    def test_add_failure_message_none(self):
        self.assertFalse(self.repository.add(21, 'name3', ''))
    def test_add_failure_double_id(self):
        self.assertTrue(self.repository.add(213, 'name4', 'message4'))
        self.assertFalse(self.repository.add(213, 'name5', 'message5'))

    def test_get_by_id_failure(self):
        self.assertEqual(self.repository.get_by_id(213), None)
    def test_get_by_id_success(self):
        self.assertTrue(self.repository.add(213, 'name4', 'message4'))
        self.assertEqual(self.repository.get_by_id(213), Comment(213, 'name4', 'message4'))

    def test_get_by_name_failure(self):
        self.assertTrue(self.repository.add(213, 'name1', 'message4'))
        self.assertNotEqual(self.repository.get_by_name('name1'), None)
    def test_get_by_name_success(self):
        self.assertTrue(self.repository.add(213, 'name1', 'message4'))
        self.assertNotEqual(self.repository.get_by_name('name1'), None)
    def test_double_get_by_name_success(self):
        self.assertTrue(self.repository.add(213, 'name1', 'message4'))
        self.assertTrue(self.repository.add(214, 'name1', 'message5'))
        self.assertEqual(self.repository.get_by_name('name1'), [Comment(213, 'name1', 'message4'), Comment(214, 'name1', 'message5')])

    def test_update_failure(self):
        self.assertTrue(self.repository.add(213, 'name1', 'message4'))
        self.assertFalse(self.repository.update(2, 'new_message'))
    def test_update_success(self):
        self.assertTrue(self.repository.add(213, 'name1', 'message4'))
        self.assertTrue(self.repository.update(213, 'new_message'))

    def test_delete_failure(self):
        self.assertTrue(self.repository.add(213, 'name1', 'message4'))
        self.assertFalse(self.repository.delete(2))
    def test_delete_success(self):
        self.assertTrue(self.repository.add(213, 'name1', 'message4'))
        self.assertTrue(self.repository.delete(213))