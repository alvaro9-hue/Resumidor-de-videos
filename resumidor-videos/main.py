#!/usr/bin/env python3
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.orchestrator import process_videos


def main():
    urls = sys.argv[1:]

    if not urls:
        print("Uso: python main.py <url_youtube_1> [url_youtube_2 ...]")
        print("Ejemplo: python main.py https://www.youtube.com/watch?v=VIDEO_ID")
        sys.exit(1)

    process_videos(urls)


if __name__ == "__main__":
    main()
