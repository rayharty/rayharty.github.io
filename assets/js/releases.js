// =====================================================================
//  Vydané nahrávky, nejnovější první (ta se ukáže i nahoře na úvodu).
//
//  Nová vydání sem doplňuje automaticky .github/workflows/releases.yml
//  (každou hodinu se podívá na Apple Music, Spotify a YouTube).
//  Ručně se dá cokoli upravit nebo smazat – automatika vyplněné údaje
//  nepřepisuje a smazané vydání znovu nepřidá. Musí ale zůstat platný
//  JSON: texty v uvozovkách "…", žádná čárka za posledním prvkem.
//
//  type: "single" | "ep" | "album"
//  cover: obal (čtverec 1000×1000 px) v assets/img/covers
//  spotify / appleMusic / youtube: odkazy na ikonách (prázdné se nezobrazí)
// =====================================================================

SITE.releases = [
  {
    "title": "oh damn",
    "type": "album",
    "year": 2026,
    "cover": "assets/img/covers/oh-damn.jpg",
    "spotify": "https://open.spotify.com/album/10fziD4ri0vRjqIiL27ov5",
    "appleMusic": "https://music.apple.com/cz/album/oh-damn/6845435511",
    "youtube": "https://music.youtube.com/playlist?list=OLAK5uy_n9gi_wpiTBnJbykbPg-f-2FoHd0slZwxQ"
  },
  {
    "title": "friendly advice",
    "type": "single",
    "year": 2026,
    "cover": "assets/img/covers/friendly-advice.jpg",
    "spotify": "https://open.spotify.com/track/5rrIkfFZyMlYXk7q6Oh4Hv",
    "appleMusic": "https://music.apple.com/cz/album/friendly-advice-single/6838477615",
    "youtube": "https://www.youtube.com/watch?v=coKDPSqOAaY"
  },
  {
    "title": "the world is spinning (demo)",
    "type": "single",
    "year": 2026,
    "cover": "assets/img/covers/the-world-is-spinning.jpg",
    "spotify": "https://open.spotify.com/track/7AVFTibpwL3vFm9a5njG5d",
    "appleMusic": "https://music.apple.com/cz/album/the-world-is-spinning-demo-single/1881255500",
    "youtube": "https://www.youtube.com/watch?v=zDacJXE52W8"
  },
  {
    "title": "fomo",
    "type": "single",
    "year": 2026,
    "cover": "assets/img/covers/fomo.jpg",
    "spotify": "https://open.spotify.com/track/5rjDo5svzy5l32cqBmngrF",
    "appleMusic": "https://music.apple.com/cz/album/fomo-single/1877581005",
    "youtube": "https://www.youtube.com/watch?v=Dm9zoJQu-_0"
  }
];
