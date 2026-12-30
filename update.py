"""Writes likes.json: how many likes each game has, from Roblox's own public count.

A Roblox server cannot read its game's likes, so the games read this file.
The file is written only when a number changes, or once a day so the schedule stays on.
"""
import json
import time
import urllib.request

GAMES = [10787043345, 10796295406, 10796281370]
URL = "https://games.roblox.com/v1/games/votes?universeIds=" + ",".join(map(str, GAMES))
FILE = "likes.json"
DAY = 24 * 3600


def read_likes():
    last = None
    for wait in (0, 5, 20):
        time.sleep(wait)
        try:
            with urllib.request.urlopen(URL, timeout=20) as r:
                data = json.load(r)["data"]
            likes = {str(d["id"]): int(d["upVotes"]) for d in data}
            missing = [g for g in GAMES if str(g) not in likes]
            if missing:
                raise ValueError(f"no count for {missing}")
            return {str(g): likes[str(g)] for g in GAMES}
        except Exception as e:  # noqa: BLE001 (any failure is worth another try)
            last = e
    raise SystemExit(f"Roblox did not answer: {last}")


def main():
    likes = read_likes()
    now = int(time.time())
    try:
        with open(FILE) as f:
            old = json.load(f)
    except (OSError, ValueError):
        old = {}
    if old.get("likes") == likes and now - old.get("at", 0) < DAY:
        print("no change")
        return
    with open(FILE, "w") as f:
        json.dump({"at": now, "likes": likes}, f)
        f.write("\n")
    print("written", likes)


if __name__ == "__main__":
    main()
