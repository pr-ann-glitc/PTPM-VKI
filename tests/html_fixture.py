import requests
from pathlib import Path

url = "https://habr.com/ru/companies/ruvds/articles/1092326/comments/"
resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
resp.raise_for_status()

path = Path("fixtures/habr_page.html")
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(resp.text, encoding="utf-8")