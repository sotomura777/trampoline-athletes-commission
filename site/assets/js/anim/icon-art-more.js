// The twelve icons of the same family for the pages that had none.
export const ADDED = {
  synchronised: `
    <g class="mi-bed">
    <g transform="translate(-1 4)">
    <rect width="26" height="19" rx="5" fill="#1f4fd8"/>
    <rect x="4" y="4" width="18" height="11" fill="#eef1f7"/>
    <path d="M4 7h18M4 12h18M8.5 4v11M17.5 4v11" stroke="#e2414f" stroke-width=".8"/>
    </g>
    </g>
    <g class="mi-bed">
    <g transform="translate(23 25)">
    <rect width="26" height="19" rx="5" fill="#1f4fd8"/>
    <rect x="4" y="4" width="18" height="11" fill="#eef1f7"/>
    <path d="M4 7h18M4 12h18M8.5 4v11M17.5 4v11" stroke="#e2414f" stroke-width=".8"/>
    </g>
    </g>`,
  doubleMini: `
    <path d="M7 36l3-12M17 36l-1-18M28 36v-18" stroke="url(#mi-stV)" stroke-width="2.5"/>
    <g class="mi-bed">
    <path d="M2 25L14 15H31" fill="none" stroke="#1f4fd8" stroke-width="7" stroke-linejoin="round"/>
    <path d="M3 23L14 14H31" fill="none" stroke="#fff" stroke-width="2.5"/>
    <path d="M20 12v4M27 12v4" stroke="#e2414f" stroke-width="1.6"/>
    </g>
    <rect x="33" y="29" width="15" height="8" rx="1.5" fill="#0f23a0"/>
    <path d="M36 30h9" stroke="#fff" stroke-width="2"/>`,
  tumbling: `
    <path d="M12 6h24l9 37H3z" fill="#d81e3a"/>
    <path d="M12 6l-9 37M36 6l9 37" stroke="#8d1024" stroke-width="2"/>
    <path d="M23 6h2l1.5 37h-5z" fill="#fff"/>
    <path d="M10 14h28M8 23h32M6 33h36" stroke="#8d1024" stroke-opacity=".45"/>
    <g class="mi-drop">
    <rect x="9" y="1" width="30" height="9" rx="2" fill="#1f4fd8"/>
    <rect x="14" y="3.5" width="20" height="4" fill="none" stroke="#fff" stroke-width="1.2"/>
    </g>`,
  recordBook: `
    <rect x="21" y="1" width="6" height="7" rx="1.5" fill="url(#mi-stV)"/>
    <rect x="36" y="8" width="5" height="6" rx="1.5" fill="url(#mi-stV)" transform="rotate(42 38 11)"/>
    <circle cx="24" cy="27" r="19" fill="url(#mi-st)"/>
    <circle cx="24" cy="27" r="15.5" fill="#fff"/>
    <path d="M24 14v3M24 37v3M11 27h3M34 27h3" stroke="#0b1b6e" stroke-width="1.8"/>
    <path d="M24 27V14A13 13 0 0 1 35.3 20.5z" fill="#e60046" opacity=".22"/>
    <g class="mi-spin" style="--o:0% 100%">
    <path d="M24 27l8.5-5" stroke="#e60046" stroke-width="2.6" stroke-linecap="round"/>
    </g>
    <circle cx="24" cy="27" r="2.4" fill="#0b1b6e"/>`,
  powerRanking: `
    <rect x="2" y="42" width="44" height="4" rx="1.5" fill="#0f23a0"/>
    <g class="mi-up1">
    <rect x="4" y="24" width="12" height="18" rx="3" fill="url(#mi-stV)"/>
    <path d="M4 29l12-2M4 32.6l12-2M4 36.2l12-2M4 39.8l12-2" stroke="#3a3f4b" stroke-opacity=".7"/>
    <rect x="4" y="23" width="12" height="4" rx="1.5" fill="#1f4fd8"/>
    </g>
    <g class="mi-up3">
    <rect x="18" y="6" width="12" height="36" rx="3" fill="url(#mi-stV)"/>
    <path d="M18 11l12-2M18 14.6l12-2M18 18.2l12-2M18 21.8l12-2M18 25.4l12-2M18 29l12-2M18 32.6l12-2M18 36.2l12-2M18 39.8l12-2"
      stroke="#3a3f4b" stroke-opacity=".7"/>
    <rect x="18" y="5" width="12" height="4" rx="1.5" fill="#e60046"/>
    </g>
    <g class="mi-up2">
    <rect x="32" y="15" width="12" height="27" rx="3" fill="url(#mi-stV)"/>
    <path d="M32 20l12-2M32 23.6l12-2M32 27.2l12-2M32 30.8l12-2M32 34.4l12-2M32 38l12-2" stroke="#3a3f4b" stroke-opacity=".7"/>
    <rect x="32" y="14" width="12" height="4" rx="1.5" fill="#1f4fd8"/>
    </g>`,
  predictions: `
    <g class="mi-tilt">
    <rect x="21.5" y="26" width="5" height="19" rx="2" fill="#c9a26b"/>
    <rect x="8" y="3" width="32" height="26" rx="5" fill="#0f23a0" stroke="#0b1b6e"/>
    <text x="24" y="24" text-anchor="middle" font-family="Barlow Condensed" font-weight="800" font-size="22" fill="#fff" >?</text>
    </g>`,
  votes: `
    <g class="mi-drop">
    <rect x="14" y="2" width="20" height="22" rx="1.5" fill="#fff" stroke="#c9d0e4"/>
    <path d="M19 11h10M24 6v10" stroke="#e60046" stroke-width="2.6"/>
    </g>
    <path d="M4 20h40v23a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3z" fill="#1f4fd8"/>
    <rect x="2" y="17" width="44" height="7" rx="2" fill="#2f62f2"/>
    <rect x="11" y="19.5" width="26" height="2.4" rx="1.2" fill="#071250"/>
    <path d="M14 28v14M24 28v14M34 28v14" stroke="#fff" stroke-opacity=".28" stroke-dasharray="2 2"/>`,
  live: `
    <path d="M22 33L12 47M22 33l10 14M22 33v14" stroke="#3f4450" stroke-width="2.6" stroke-linecap="round"/>
    <rect x="3" y="13" width="30" height="20" rx="4" fill="#0b1438"/>
    <rect x="7" y="17" width="13" height="9" rx="1.5" fill="#1f4fd8"/>
    <path d="M33 19l12-6v20l-12-6z" fill="url(#mi-st)"/>
    <path d="M9 13V9h16v4" fill="none" stroke="#3f4450" stroke-width="2.6"/>
    <circle class="mi-beat" cx="27" cy="19" r="3" fill="#ff2d5f"/>`,
  hallOfFame: `
    <path d="M3 3h42" stroke="url(#mi-stV)" stroke-width="4" stroke-linecap="round"/>
    <g class="mi-swing">
    <path d="M9 5h30v31l-15 8-15-8z" fill="#fff" stroke="#c9d0e4"/>
    <path d="M9 5h30v9H9z" fill="#e60046"/>
    <text x="24" y="31" text-anchor="middle" font-family="Barlow Condensed" font-weight="800" font-size="15" fill="#0f23a0" >HOF</text>
    </g>`,
  legends: `
    <g class="mi-tilt">
    <rect x="9" y="2" width="30" height="43" rx="4" fill="url(#mi-gd)"/>
    <rect x="12.5" y="5.5" width="23" height="28" rx="2" fill="#0f23a0"/>
    <circle cx="24" cy="13.5" r="3" fill="#fff"/>
    <path d="M18.5 8.5L22 17.5v13h4v-13l3.5-9" fill="none" stroke="#fff" stroke-width="2.8" stroke-linejoin="round"
      stroke-linecap="round"/>
    <path d="M15 38h18M18 41.5h12" stroke="#6d4a05" stroke-width="1.8"/>
    </g>`,
  race: `
    <path d="M2 12h20M0 24h16M4 36h18" stroke="#1f4fd8" stroke-width="3" stroke-linecap="round"/>
    <g class="mi-run">
    <g transform="rotate(-6 31 24)">
    <rect x="17" y="7" width="28" height="34" rx="3" fill="#fff" stroke="#c9d0e4"/>
    <rect x="17" y="7" width="28" height="8" rx="3" fill="#e60046"/>
    <text x="31" y="36" text-anchor="middle" font-family="Barlow Condensed" font-weight="800" font-size="22" fill="#0b1b6e" >1</text>
    </g>
    </g>`,
  guide: `
    <g class="mi-page">
    <rect x="8" y="4" width="32" height="41" rx="3" fill="#fff" stroke="#c9d0e4"/>
    <rect x="8" y="4" width="32" height="9" rx="3" fill="#0b1b6e"/>
    <circle cx="14" cy="19" r="1.9" fill="#e60046"/>
    <path d="M19 19h15" stroke="#9aa6cc" stroke-width="2.2"/>
    <circle cx="14" cy="25" r="1.9" fill="#1f4fd8"/>
    <path d="M19 25h11" stroke="#9aa6cc" stroke-width="2.2"/>
    <circle cx="14" cy="31" r="1.9" fill="#1f4fd8"/>
    <path d="M19 31h14" stroke="#9aa6cc" stroke-width="2.2"/>
    <circle cx="14" cy="37" r="1.9" fill="#1f4fd8"/>
    <path d="M19 37h9" stroke="#9aa6cc" stroke-width="2.2"/>
    </g>`,
};
