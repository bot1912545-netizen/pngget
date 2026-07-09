from flask import Flask, request, jsonify, Response, redirect
import requests
from urllib.parse import quote

app = Flask(__name__)

# Change these if your repo/branch is different
GITHUB_USER = "bot1912545-netizen"
GITHUB_REPO = "ALL_LATEST_ITEM"
GITHUB_BRANCH = "main"

FOLDERS = [
    "AVATARS",
    "BANNERS",
    "BOTTOMS",
    "CHARACTERS",
    "FACEPAINTS",
    "HEADS",
    "MASKS",
    "PINS",
    "SHOES",
    "TOPS",
]

RAW_BASE = f"https://raw.githubusercontent.com/{GITHUB_USER}/{GITHUB_REPO}/{GITHUB_BRANCH}"


def normalize_pngid(pngid: str) -> str:
    pngid = (pngid or "").strip().replace("/", "").replace("\\\\", "")
    if not pngid:
        return ""
    if not pngid.lower().endswith(".png"):
        pngid += ".png"
    return pngid


def github_raw_url(folder: str, filename: str) -> str:
    return f"{RAW_BASE}/{quote(folder)}/{quote(filename)}"


def find_png(filename: str):
    # Check each folder with HEAD first; fallback to GET if HEAD is blocked.
    for folder in FOLDERS:
        url = github_raw_url(folder, filename)
        try:
            r = requests.head(url, timeout=8, allow_redirects=True)
            if r.status_code == 200:
                return folder, url
            if r.status_code in (403, 405):
                g = requests.get(url, timeout=8, stream=True)
                if g.status_code == 200:
                    g.close()
                    return folder, url
                g.close()
        except requests.RequestException:
            continue
    return None, None


@app.route("/")
def home():
    return jsonify({
        "status": "ok",
        "api": "GitHub PNG Finder",
        "endpoint": "/getpng?pngid=214049008.png",
        "repo": f"{GITHUB_USER}/{GITHUB_REPO}",
        "branch": GITHUB_BRANCH,
        "folders": FOLDERS,
    })


@app.route("/getpng")
def get_png():
    pngid = normalize_pngid(request.args.get("pngid", ""))
    if not pngid:
        return jsonify({
            "status": "error",
            "message": "Missing pngid. Example: /getpng?pngid=214049008.png"
        }), 400

    folder, url = find_png(pngid)
    if not url:
        return jsonify({
            "status": "not_found",
            "pngid": pngid,
            "searched_folders": FOLDERS,
            "repo": f"{GITHUB_USER}/{GITHUB_REPO}",
        }), 404

    # Default: redirect to the raw GitHub image. Browser will show PNG directly.
    mode = request.args.get("mode", "redirect").lower()
    if mode == "json":
        return jsonify({
            "status": "found",
            "pngid": pngid,
            "folder": folder,
            "url": url,
        })

    if mode == "proxy":
        try:
            img = requests.get(url, timeout=15)
            if img.status_code != 200:
                return jsonify({"status": "error", "message": "Failed to fetch image"}), 502
            return Response(img.content, mimetype="image/png", headers={
                "Cache-Control": "public, max-age=86400"
            })
        except requests.RequestException:
            return jsonify({"status": "error", "message": "Failed to fetch image"}), 502

    return redirect(url, code=302)


# Vercel looks for variable named app
