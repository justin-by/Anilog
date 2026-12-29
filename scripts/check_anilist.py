"""
Makes three real calls to AniList to check that our queries still work.
Run from the Anilog folder: python3 scripts/check_anilist.py
"""
import datetime
import importlib.util

# Loaded by path so that this works without a database or installed packages
spec = importlib.util.spec_from_file_location('anilist', 'app/anilist.py')
anilist = importlib.util.module_from_spec(spec)
spec.loader.exec_module(anilist)

year = datetime.date.today().year

shows = anilist.browse(year=year)
assert shows and all(show['year'] == year for show in shows), f'Wrong shows for {year}'
print(f'{year}: {len(shows)} shows, top one is {shows[0]["title"]}')

upcoming = anilist.browse(year=year + 1, season='WINTER')
print(f'Winter {year + 1}: {len(upcoming)} shows')

anime, characters = anilist.get_anime(shows[0]['id'])
print(f'{anime["title"]}: {len(characters)} characters, trailer {anime["trailer"]}')
print('AniList check passed')
