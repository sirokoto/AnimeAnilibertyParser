from argparse import ArgumentParser as ap
from anilibria_parser import AnilibriaParser
from anime_parsers_ru import KodikParser, KodikSearch
from anime_parsers_ru.errors import UnexpectedBehavior
from colorama import init as colorama_init
from pathlib import Path
from asyncio import run
import json as j
colorama_init()

def get_token(TOKEN_FILE:str = 'KODIK_TOKEN.txt'):
    kp = KodikParser()
    try:
        with open(TOKEN_FILE, 'r') as f:
            try:
                KODIK_TOKEN = f.readline()
                f.close()
                if not KODIK_TOKEN: 
                    with open(TOKEN_FILE, 'w') as f:
                        f.write((KODIK_TOKEN := kp.get_token()))
                        f.close()
            except SystemError: raise exit()
    except FileNotFoundError as e:
        print("Oopsie, there is an error {}", e)
    with open(TOKEN_FILE, 'w') as f:
        f.write((KODIK_TOKEN := kp.get_token()))
        f.close()
    return KODIK_TOKEN

KODIK_TOKEN: str = get_token()

def main(args):
    anilibria_parser = AnilibriaParser(args)
    if args.api.lower() == 'aniliberty':
        try:
            (_ok, anime) = anilibria_parser.search(args.search)
            if not _ok:
                print(f"Anime not found. 😭")
                raise SystemExit()
            for i in range(len(anime)):
                print(f'{i+1}. {anime[i]["name"]["main"]}')
            choice = int(input("Choose anime by number: "))
            anilibria_parser.print_info_about_release(anime[choice-1]['id'])
            anilibria_parser.check_release(anime[choice-1]["id"]) if args.debug else ...
        except KeyboardInterrupt:
            raise SystemExit()
        if args.download:
            release = anilibria_parser.check_release(anime[choice-1]["id"])
            run(anilibria_parser.download_magnet(release[0]["magnet"], directory=args.directory))
    elif args.api.lower() == 'kodikapi':
        try:
            kodik = KodikParser(token=KODIK_TOKEN, proxy=args.proxy)
        except UnexpectedBehavior: kodik = KodikParser(token=KODIK_TOKEN, proxy=args.proxy)
        query = KodikSearch(token=KODIK_TOKEN, proxy=args.proxy).title(args.search)
        data = query.execute()
        for el in data.results:
            res = el.material_data()
            print(f'{res['title']}')
        # for i in res:
        #     try:
        #         print(i['id'], i['title'], i['translation']['title'],i['material_data']['all_genres'],i['material_data']['anime_genres'])
        #         # print(i)
        #     except KeyError: ...
if __name__ == "__main__":
    parser = ap(prog=__doc__, usage='%(prog)s -[sdpiea]')
    parser.add_argument('-s', '--search', type=str, help='searches by name')
    parser.add_argument('-d', '--download', action="store_true", help='downloads entire season via torrent')
    parser.add_argument('-D', '--directory', type=Path, default=Path('anime'), help='directory where files downloaded. (default directory: %(default)s)')
    parser.add_argument('--debug', action="store_true", help='shows some debug information (may be useless)')
    parser.add_argument('-i','--info', action="store_true", help='shows short information about anime: name, english name, episodes count, description, genres')
    parser.add_argument('-e', '--episodes', type=str, help='specify which episode/s to download. Example: -e 5, -e 3-8')
    parser.add_argument('-p', '--download-preview', type=int, help='downloads preview of anime')
    parser.add_argument('-a', '--api', choices=["AniLiberty", "KodikAPI"], default='AniLiberty', help='API to use: KodikAPI or AniLibertyAPI (default: %(default)s)')
    parser.add_argument('-P', '--proxy', type=str, default=None, help='proxy for KodikAPI')
    args = parser.parse_args()
    main(args) 
