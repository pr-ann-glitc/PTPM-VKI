import sqlite3 as sql

from src.comment_dataclass import Comment
from src.repository_interface import IRepository


class DatabaseRepository(IRepository):
    def __init__(self, db_path: str = ":memory:"):
        self.db_path = db_path
        self.connection = sql.connect(db_path)
        self.connection.row_factory = sql.Row
        self._create_table()

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def _create_table(self):
        self.connection.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                message TEXT NOT NULL
            )
        ''')
        self.connection.commit()

    def get_by_id(self, comment_id: int):
        cursor = self.connection.execute(
            'SELECT * FROM comments WHERE id = ?', (comment_id,)
        )
        row = cursor.fetchone()
        return Comment(row["id"], row["name"], row["message"]) if row else None

    def get_by_name(self, username: str):
        cursor = self.connection.execute(
            'SELECT * FROM comments WHERE name = ?', (username,)
        )
        return [Comment(r["id"], r["name"], r["message"]) for r in cursor.fetchall()]

    def add(self, comment_id: int, username: str, message: str) -> bool:
        # типы и длины — None проверяем ПЕРВЫМ
        if not isinstance(comment_id, int) or comment_id <= 0:
            return False
        if username is None or not isinstance(username, str):
            return False
        if len(username.strip()) == 0 or len(username) > 256:
            return False
        if message is None or not isinstance(message, str):
            return False
        if len(message.strip()) == 0 or len(message) > 8096:
            return False

        try:
            self.connection.execute(
                'INSERT INTO comments (id, name, message) VALUES (?, ?, ?)',
                (comment_id, username, message),
            )
            self.connection.commit()
            return True
        except sql.IntegrityError:
            return False

    def update(self, comment_id: int, new_message: str) -> bool:
        if new_message is None or not isinstance(new_message, str):
            return False
        if len(new_message.strip()) == 0 or len(new_message) > 8096:
            return False
        cur = self.connection.execute(
            'UPDATE comments SET message = ? WHERE id = ?',
            (new_message, comment_id),
        )
        self.connection.commit()
        return cur.rowcount > 0

    def delete(self, comment_id: int) -> bool:
        cursor = self.connection.execute(
            'DELETE FROM comments WHERE id = ?', (comment_id,)
        )
        self.connection.commit()
        return cursor.rowcount > 0