from typing import Any, Optional
from colorama import Fore, Style
from config import BASE_URL
from urllib.parse import quote
import requests as rq
import json as j
from torrent_downloader import MagnetDownloader
from pathlib import Path


class AnilibriaParser:
    def __init__(self, args):
        self.args = args
    def print_debug(self, *values:object, sep: Optional[str] = ' ', end: Optional[str] = "\n") -> None: # Print Debug
        print(f"{Fore.CYAN+'DEBUG'+Style.RESET_ALL}:", *values, end=end, sep=sep)
        
    def search(self, name: str) -> tuple[bool, Any]:
        url = f"{BASE_URL}/app/search/releases?query={quote(name)}"
        self.print_debug('Search func', name, url) if self.args.debug else ...
        res = rq.get(url).json()
        if len(res) != 0: 
            return (True, res)
        else:
            return(False, {})
    def check_release(self, _id: int): # Check release
        url = f"{BASE_URL}/anime/torrents/release/{_id}"
        self.print_debug('Check release func', _id, url) if self.args.debug else ...
        res = rq.get(url).json()
        return res
    def style_text(self, title:str,res:Any) -> str:
        return f'{Fore.LIGHTGREEN_EX+title+Style.RESET_ALL}: {res}'
    def print_info_about_release(self, _id: int):
        url = f"{BASE_URL}/anime/releases/{_id}"
        self.print_debug('Print info about release func', _id, url) if self.args.debug else ...
        res = rq.get(url).json()
        print(
            f'{self.style_text("Название", res["name"]["main"])}', 
            f'{self.style_text("Английское название", res["name"]["english"])}', 
            f'{self.style_text("Количество эпизодов", res["episodes_total"])}',
            f'{self.style_text("Жанры", ", ".join([i["name"] for i in res["genres"]]))}',
            f'{self.style_text("Описание", res["description"])}', 
            sep='\n') if self.args.info else ...
    async def download_magnet(self, magnet: str, directory:Optional[Path] = None):
        if directory is None: directory = self.args.directory
        if not self.args.episodes: ...
        else:
            _ta: list[str] = self.args.episodes.split(',')
            processed_items = []
            for _t in _ta:
                if '-' in _t:
                    ranges = "-".join([str(int(i) - 1) for i in _t.split('-')])
                    processed_items.append(ranges)
                else:
                    single = str(int(_t) - 1)
                    processed_items.append(single)
            output_string = ",".join(processed_items)
            magnet += f'&so={output_string}'
        self.print_debug('Download magnet func', f"{magnet[:20]} in directory: {directory}") if self.args.debug else ...
        magnet_downloader = MagnetDownloader(magnet, self.args.directory)
        await magnet_downloader.start_download()
