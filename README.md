# Flask Vercel GitHub PNG API

Deploy on Vercel. Edit `api/index.py` repo settings if needed.

## Endpoints

- `/` API info
- `/getpng?pngid=214049008.png` redirects to PNG
- `/getpng?pngid=214049008` also works
- `/getpng?pngid=214049008.png&mode=json` returns matched folder and raw URL
- `/getpng?pngid=214049008.png&mode=proxy` returns image through API

## Repo config

```py
GITHUB_USER = "bot1912545-netizen"
GITHUB_REPO = "ALL_LATEST_ITEM"
GITHUB_BRANCH = "main"
```
