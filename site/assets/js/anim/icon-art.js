// The eight approved icons, drawn as before, with the moving parts in groups (classes mi-..., see assets/css/anim.css).
export const APPROVED = {
  home: `
    <g class="mi-bed">
    <rect x="2" y="9" width="44" height="30" rx="9" fill="#1f4fd8"/>
    <rect x="9" y="15" width="30" height="18" fill="#eef1f7"/>
    <path d="M9 19h30M9 29h30M16 15v18M32 15v18" stroke="#e2414f"/>
    <path d="M21.5 24h5M24 21.5v5" stroke="#e2414f" stroke-width="1.6"/>
    </g>`,
  statistics: `
    <rect x="3" y="9" width="42" height="28" rx="5" fill="#0b1438"/>
    <rect x="5" y="11" width="38" height="24" rx="3.5" fill="#101b4a"/>
    <text x="24" y="27" text-anchor="middle" font-family="Barlow Condensed" font-weight="700" font-size="15" fill="#ff3d63"
      class="mi-number">17.25</text>
    <path d="M9 31h4M14 31h4" stroke="#5b6cff" stroke-width="2"/>
    <path d="M19 31h4" stroke="#2a3576" stroke-width="2"/>
    <rect x="18" y="37" width="12" height="4" fill="#3f4450"/>
    <rect x="13" y="41" width="22" height="2.5" rx="1" fill="#5b6170"/>`,
  proposals: `
    <g class="mi-tilt">
    <rect x="21.5" y="26" width="5" height="19" rx="2" fill="#c9a26b"/>
    <rect x="8" y="3" width="32" height="26" rx="5" fill="#fff" stroke="#d4d9e6"/>
    <text x="24" y="22" text-anchor="middle" font-family="Barlow Condensed" font-weight="700" font-size="17" fill="#0b1b6e" >9.8</text>
    </g>`,
  ideas: `
    <g class="mi-spr">
    <path d="M14 6q-8 0-8 6M34 42q8 0 8-6" fill="none" stroke="url(#mi-st)" stroke-width="3" stroke-linecap="round"/>
    <rect x="13" y="4" width="22" height="40" rx="6" fill="url(#mi-stV)"/>
    <path d="M13 7l22-3M13 11l22-3M13 15l22-3M13 19l22-3M13 23l22-3M13 27l22-3M13 31l22-3M13 35l22-3M13 39l22-3M13 43l22-3"
      stroke="#3a3f4b" stroke-opacity=".65" stroke-width="1.2"/>
    </g>`,
  commission: `
    <g class="mi-l">
    <rect x="3" y="12" width="17" height="21" rx="2" fill="#0f23a0" transform="rotate(-10 11 22)"/>
    </g>
    <g class="mi-r">
    <rect x="28" y="12" width="17" height="21" rx="2" fill="#e60046" transform="rotate(10 36 22)"/>
    </g>
    <rect x="14" y="9" width="20" height="25" rx="2" fill="#fff" stroke="#d4d9e6"/>
    <text x="24" y="27" text-anchor="middle" font-family="Barlow Condensed" font-weight="700" font-size="14" fill="#0b1b6e" >06</text>`,
  calendar: `
    <rect x="7" y="9" width="34" height="34" rx="3" fill="#e4e9f7"/>
    <g class="mi-page">
    <rect x="7" y="18" width="34" height="25" rx="2" fill="#fff"/>
    <text x="24" y="37" text-anchor="middle" font-family="Barlow Condensed" font-weight="700" font-size="18" fill="#0b1b6e" >DEC</text>
    <path d="M7 43h34" stroke="#e60046" stroke-width="2"/>
    </g>
    <rect x="7" y="9" width="34" height="10" rx="3" fill="#0f23a0"/>
    <rect x="13" y="5" width="3" height="8" rx="1.5" fill="url(#mi-stV)"/>
    <rect x="32" y="5" width="3" height="8" rx="1.5" fill="url(#mi-stV)"/>`,
  results: `
    <rect class="mi-up2" x="3" y="24" width="14" height="18" rx="1.5" fill="#1f4fd8"/>
    <rect class="mi-up1" x="31" y="29" width="14" height="13" rx="1.5" fill="#0f23a0"/>
    <g class="mi-up3">
    <rect x="17" y="14" width="14" height="28" rx="1.5" fill="#fff" stroke="#b9c1d8"/>
    <text x="24" y="27" text-anchor="middle" font-family="Barlow Condensed" font-weight="700" font-size="11" fill="#e60046" >1</text>
    <rect x="17" y="14" width="14" height="3" fill="#1f4fd8"/>
    </g>`,
  search: `
    <g class="mi-look">
    <rect x="29" y="30" width="7" height="16" rx="3" fill="#0b1b6e" transform="rotate(-45 32 38)"/>
    <circle cx="20" cy="20" r="15" fill="url(#mi-st)"/>
    <circle cx="20" cy="20" r="11.5" fill="#dfe6fb"/>
    <path d="M12 14h16M12 18h16M12 22h16M12 26h16M14 12v16M18 10v20M22 10v20M26 12v16" stroke="#fff" stroke-width="1.2"/>
    <path d="M8.5 20h23" stroke="#e2414f" stroke-width="1.4"/>
    <circle cx="16" cy="15" r="4" fill="#fff" opacity=".6"/>
    </g>`,
};

export const METALS = `
    <linearGradient id="mi-st" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#f4f6fa"/>
    <stop offset=".45" stop-color="#9aa1b2"/>
    <stop offset=".7" stop-color="#e9edf5"/>
    <stop offset="1" stop-color="#4a4f5c"/>
    </linearGradient>
    <linearGradient id="mi-stV" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#4a4f5c"/>
    <stop offset=".3" stop-color="#e9edf5"/>
    <stop offset=".5" stop-color="#fff"/>
    <stop offset=".8" stop-color="#9aa1b2"/>
    <stop offset="1" stop-color="#3f4450"/>
    </linearGradient>
    <linearGradient id="mi-gd" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#fff0a8"/>
    <stop offset=".4" stop-color="#eab92f"/>
    <stop offset=".65" stop-color="#ffe88c"/>
    <stop offset="1" stop-color="#a8740c"/>
    </linearGradient>`;
