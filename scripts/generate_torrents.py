#!/usr/bin/env python3
"""
Generate .torrent files for Monero release binaries.
Run during the release process to create BitTorrent downloads.

Usage:
  python3 generate_torrents.py --release-dir /path/to/release/ --output-dir /path/to/torrents/

Requires: pip install torrentool
"""
import os
import sys
import argparse
import hashlib

try:
    from torrentool.api import Torrent
except ImportError:
    print("Please install torrentool: pip install torrentool")
    sys.exit(1)

# Open BitTorrent trackers for the Monero project
TRACKERS = [
    "udp://tracker.opentrackr.org:1337/announce",
    "udp://tracker.coppersurfer.tk:6969/announce",
    "udp://tracker.leechers-paradise.org:6969/announce",
    "udp://9.rarbg.to:2710/announce",
    "udp://tracker.internetwarriors.net:1337/announce",
    "udp://open.stealth.si:80/announce",
    "http://tracker.opentrackr.org:1337/announce",
    "http://tracker.internetwarriors.net:1337/announce",
]

# DHT-only (no tracker) — works for most modern clients
# Uncomment to use magnet links instead of tracker torrents
# TRACKERS = []

def create_torrent(filepath: str, output_dir: str, comment: str = "") -> str:
    """Create a .torrent file for a single binary."""
    torrent = Torrent.create_from(filepath)

    for tracker in TRACKERS:
        torrent.add_tracker(tracker)

    torrent.is_private = False
    torrent.comment = comment or f"Monero release — {os.path.basename(filepath)}"

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    torrent_name = os.path.basename(filepath) + ".torrent"
    torrent_path = os.path.join(output_dir, torrent_name)
    torrent.to_file(torrent_path)

    # Print magnet link
    magnet = torrent.magnet_link
    print(f"  Magnet: {magnet}")
    print(f"  Torrent: {torrent_path}")

    return torrent_path

def main():
    parser = argparse.ArgumentParser(description="Generate .torrent files for Monero releases")
    parser.add_argument("--release-dir", required=True, help="Directory containing release binaries")
    parser.add_argument("--output-dir", required=True, help="Directory to write .torrent files")
    parser.add_argument("--comment", default="", help="Torrent comment")
    args = parser.parse_args()

    print(f"Generating torrents from: {args.release_dir}")
    print(f"Output directory: {args.output_dir}")
    print(f"Trackers: {len(TRACKERS)}")
    print()

    count = 0
    for filename in sorted(os.listdir(args.release_dir)):
        filepath = os.path.join(args.release_dir, filename)
        if not os.path.isfile(filepath):
            continue
        # Skip already-generated torrents, hashes, signatures
        if filename.endswith(('.torrent', '.txt', '.sig', '.asc', '.md', '.html')):
            continue

        print(f"Creating torrent for: {filename} ({os.path.getsize(filepath) / 1024 / 1024:.1f} MB)")
        create_torrent(filepath, args.output_dir, args.comment)
        count += 1

    print(f"\nDone. Generated {count} torrent files.")
    print(f"Upload the .torrent files alongside the binaries on downloads.getmonero.org")

if __name__ == "__main__":
    main()
