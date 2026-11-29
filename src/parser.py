import requests
from bs4 import BeautifulSoup
from src.comment_dataclass import Comment

class ForumParser:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0'
        }
    def parse_page(self, url: str):
        response = requests.get(url, headers=self.headers, timeout=10)
        comments = []
        try:
            response.raise_for_status()
            html_text = response.text
            soup = BeautifulSoup(html_text, 'html.parser')
            links = soup.find_all('article', class_='tm-comment-thread__comment')
            for link in links:
                id = int(link.get('id', ''))
                author = link.find('a', class_='tm-user-info__username')
                message = link.find('div', class_='tm-comment__body-content')
                comments.append(Comment(
                    id = id,
                    name = author.text,
                    message=message.text
                ))
            return comments
        except requests.exceptions.HTTPError as err:
            print(f"Ошибка HTTP: {err}")
            return []

    def save_to_db(self, comments, repository):
        saved = 0
        for comment in comments:
            repository.add(comment.id, comment.name, comment.message)
            saved += 1
        return saved