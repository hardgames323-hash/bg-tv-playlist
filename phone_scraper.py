import os
import sys
from scraper import build_playlist


def update_and_push(push=True):
    entries = build_playlist()
    if not entries:
        print("\nNo links captured. Exiting without uploading.")
        return

    with open("playlist.m3u", "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n\n" + "\n\n".join(entries) + "\n")

    if push and not os.environ.get("GITHUB_ACTIONS"):
        print("\nUploading to GitHub from Phone...")
        os.system('git config user.name "TV Server Phone"')
        os.system('git config user.email "tvphone@server.local"')
        os.system("git add playlist.m3u")
        os.system('git commit -m "Auto-update playlist from Phone"')
        os.system("git push")
        print("Done! The playlist is live.")


if __name__ == "__main__":
    no_push = "--no-push" in sys.argv
    update_and_push(push=not no_push)