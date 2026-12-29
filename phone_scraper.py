import os
import sys
from scraper import build_playlist, write_playlist


def update_and_push(push=True):
    if not write_playlist(build_playlist()):
        return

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
