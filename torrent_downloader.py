# Caution: written by AI, may contain errors!!!
import asyncio
from urllib.parse import parse_qs, urlparse
import libtorrent as lt
from pathlib import Path

class MagnetDownloader:
    def __init__(self, magnet_link: str, save_path: Path = Path(".")):
        self.magnet_link = magnet_link
        self.save_path = save_path
        self.ses = lt.session({"listen_interfaces": "0.0.0.0:6881"})
        self.ses.start_dht()
        self.handle = None
    def _parse_selected_indices(self) -> set:
        """Parses individual file indices and ranges (e.g., '0,1,3-6') from the 'so' query parameter."""
        parsed_url = urlparse(self.magnet_link)
        query_params = parse_qs(parsed_url.query)

        selected_indices = set()
        if "so" in query_params:
            for part in query_params["so"][0].split(","):
                if "-" in part:
                    start, end = map(int, part.split("-"))
                    selected_indices.update(range(start, end + 1))
                else:
                    selected_indices.add(int(part))
        return selected_indices
    async def start_download(self):
        """Asynchronously adds the magnet link, fetches metadata, sorts files logically, sets priorities, and monitors progress."""
        selected_indices = self._parse_selected_indices()
        if selected_indices:
            print(f"Episodes to download: {[i+1 for i in selected_indices]}")
        params = {
            "save_path": self.save_path,
        }
        self.handle = lt.add_magnet_uri(self.ses, self.magnet_link, params)
        while not self.handle.has_metadata():
            await asyncio.sleep(1)
        torrent_info = self.handle.get_torrent_info()
        files = torrent_info.files()
        file_list = [(i, files.file_path(i)) for i in range(files.num_files())]
        file_list.sort(key=lambda x: x[1])
        for sorted_idx, (original_idx, file_path) in enumerate(file_list):
            if not selected_indices or sorted_idx in selected_indices:
                self.handle.file_priority(original_idx, 1)
            else:
                self.handle.file_priority(original_idx, 0)
        try:
            while not (s := self.handle.status()).is_finished:
                print(
                    f"Progress: {s.progress * 100:.2f}% | "
                    f"Down: {s.download_rate / 1000000:.1f} MB/s | "
                    f"Peers: {s.num_peers}",
                    end="\r",
                )
                await asyncio.sleep(1)
            print("\nDownload complete!")
        except asyncio.CancelledError:
            print("\nDownload task cancelled.")
