// =====================================================================
//  RAY HARTY – nastavení webu
//  Tady se mění odkazy, vydané nahrávky a zdroj koncertů.
//  Prázdné hodnoty ('') se na webu jednoduše nezobrazí.
// =====================================================================

const SITE = {
  // Veřejná adresa webu (s lomítkem na konci) – kvůli Googlu.
  url: 'https://rayharty.github.io/',

  // Pro Google (knowledge panel).
  founded: '2025',
  genres: ['Garage rock', 'Britpop', 'Indie rock'],

  // Odkazy na platformy (pořadí = pořadí na webu).
  links: {
    spotify: 'https://open.spotify.com/artist/3stYsX85nZlBSV6mfdntzS',
    appleMusic: 'https://music.apple.com/cz/artist/ray-harty/1692380132',
    youtube: 'https://www.youtube.com/@RayHarty',
    bandcamp: '',
    instagram: 'https://www.instagram.com/rayhartyband',
    facebook: 'https://www.facebook.com/profile.php?id=61573711757179',
    tiktok: 'https://www.tiktok.com/@rayhartyband',
  },

  // Další profily, které se na webu nezobrazují, ale Google podle nich
  // propojí kapelu do knowledge panelu (MusicBrainz, Wikidata, Discogs…).
  profiles: ['https://musicbrainz.org/artist/6772378e-cd06-47b1-a184-712742f7bc94'],

  // Booking / kontakt.
  email: 'rayhartyband@gmail.com',

  // Tracklist nového alba – běží dokola v pásu dole na úvodní obrazovce.
  tracklist: [
    'fomo',
    'friendly advice',
    'oh damn',
    'cave',
    'the greatest love song',
    'post-pubertal mental breakdown',
    'the world is spinning',
    'hey',
  ],

  // Koncerty z Google Sheets: Soubor → Sdílet → Publikovat na webu →
  // vybrat list → „Hodnoty oddělené čárkami (.csv)“ → zkopírovat odkaz.
  // Sloupce: datum | cas | mesto | misto | vstupenky | poznamka | poznamka_en
  // Tabulka je na Google Drive: Ray Harty → „Ray Harty – koncerty“. Odehrané
  // koncerty se na webu samy přesunou do okna „Předchozí koncerty“.
  concertsCsv:
    'https://docs.google.com/spreadsheets/d/e/2PACX-1vS_Fb9OROmVfUGci8UIbSynNLgh17yKnhutKcQnOxNrdrj6rOw77Xn37cgybqJ-blrtbW46CPs-QpoA/pub?gid=0&single=true&output=csv',

  // Vydané nahrávky jsou v assets/js/releases.js – nová vydání se tam
  // doplňují automaticky.
};
