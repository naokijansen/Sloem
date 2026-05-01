// Sloem — shared theme tokens, fonts, icons
const THEME = {
  light: {
    bg: '#F5F0E8',
    ink: '#1A1614',
    accent: '#2D4A3E',
    amber: '#C9A96E',
    surface: '#EDE8DF',
    muted: '#6B5F56',
    faint: '#9B8E85',
    cardBg: '#FFFFFF',
    cardShadow: '0 2px 20px rgba(26,22,20,0.07)',
    border: 'rgba(26,22,20,0.06)',
    poemQuote: '#3D3330',
    progressTrack: '#E0D9CE',
  },
  dark: {
    bg: '#1A1614',
    ink: '#F5F0E8',
    accent: '#9DBFAE',
    amber: '#D4B57A',
    surface: '#241F1C',
    muted: '#A89D94',
    faint: '#6B5F56',
    cardBg: '#241F1C',
    cardShadow: '0 2px 24px rgba(0,0,0,0.4)',
    border: 'rgba(245,240,232,0.08)',
    poemQuote: '#D8CFC4',
    progressTrack: '#3A332F',
  },
};

const FONTS = {
  serif: '"Lora", Georgia, "Times New Roman", serif',
  sans:  '"Inter", -apple-system, BlinkMacSystemFont, system-ui, sans-serif',
  mono:  '"SF Mono", "Fira Code", Menlo, monospace',
};

// Stroke icons — match design system thin-line spec (1.2 stroke)
const Icon = ({ name, size = 22, color = 'currentColor', strokeWidth = 1.3, fill }) => {
  const props = { width: size, height: size, viewBox: '0 0 24 24', fill: fill || 'none', stroke: color, strokeWidth, strokeLinecap: 'round', strokeLinejoin: 'round' };
  switch (name) {
    case 'sun': return (
      <svg {...props}>
        <circle cx="12" cy="12" r="4"/>
        <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41"/>
      </svg>
    );
    case 'calendar': return (
      <svg {...props}>
        <rect x="3" y="4" width="18" height="18" rx="2"/>
        <line x1="16" y1="2" x2="16" y2="6"/>
        <line x1="8" y1="2" x2="8" y2="6"/>
        <line x1="3" y1="10" x2="21" y2="10"/>
      </svg>
    );
    case 'bookmark': return (
      <svg {...props}>
        <path d="M19 21l-7-5-7 5V5a2 2 0 012-2h10a2 2 0 012 2z"/>
      </svg>
    );
    case 'profile': return (
      <svg {...props}>
        <circle cx="12" cy="8" r="4"/>
        <path d="M4 21c0-4.4 3.6-8 8-8s8 3.6 8 8"/>
      </svg>
    );
    case 'heart': return (
      <svg {...props}>
        <path d="M20.84 4.61a5.5 5.5 0 00-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 00-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 000-7.78z"/>
      </svg>
    );
    case 'archive': return (
      <svg {...props}>
        <polyline points="21 8 21 21 3 21 3 8"/>
        <rect x="1" y="3" width="22" height="5" rx="1"/>
        <line x1="10" y1="12" x2="14" y2="12"/>
      </svg>
    );
    case 'share': return (
      <svg {...props}>
        <circle cx="18" cy="5" r="2.5"/>
        <circle cx="6" cy="12" r="2.5"/>
        <circle cx="18" cy="19" r="2.5"/>
        <line x1="8.41" y1="13.53" x2="15.59" y2="17.47"/>
        <line x1="15.58" y1="6.53" x2="8.42" y2="10.47"/>
      </svg>
    );
    case 'search': return (
      <svg {...props}>
        <circle cx="11" cy="11" r="7"/>
        <line x1="21" y1="21" x2="16.65" y2="16.65"/>
      </svg>
    );
    case 'bell': return (
      <svg {...props}>
        <path d="M18 8a6 6 0 00-12 0c0 7-3 9-3 9h18s-3-2-3-9"/>
        <path d="M13.73 21a2 2 0 01-3.46 0"/>
      </svg>
    );
    case 'chevron-left': return (
      <svg {...props}>
        <polyline points="15 18 9 12 15 6"/>
      </svg>
    );
    case 'chevron-right': return (
      <svg {...props}>
        <polyline points="9 18 15 12 9 6"/>
      </svg>
    );
    case 'lock': return (
      <svg {...props}>
        <rect x="5" y="11" width="14" height="10" rx="2"/>
        <path d="M8 11V7a4 4 0 018 0v4"/>
      </svg>
    );
    case 'x': return (
      <svg {...props}>
        <line x1="18" y1="6" x2="6" y2="18"/>
        <line x1="6" y1="6" x2="18" y2="18"/>
      </svg>
    );
    case 'check': return (
      <svg {...props}>
        <polyline points="20 6 9 17 4 12"/>
      </svg>
    );
    case 'edit': return (
      <svg {...props}>
        <path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7"/>
        <path d="M18.5 2.5a2.121 2.121 0 113 3L12 15l-4 1 1-4 9.5-9.5z"/>
      </svg>
    );
    case 'plus': return (
      <svg {...props}>
        <line x1="12" y1="5" x2="12" y2="19"/>
        <line x1="5" y1="12" x2="19" y2="12"/>
      </svg>
    );
    default: return null;
  }
};

// The Sloem mark — minimalist raven. Strong silhouette: long pointed beak,
// elongated body, clear tail, alert pose. Reads as raven at small sizes.
const Raven = ({ size = 36, color = '#1A1614' }) => {
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" fill="none" style={{ display: 'block' }}>
      {/* legs — slim */}
      <line x1="28" y1="48" x2="27" y2="56" stroke={color} strokeWidth="1.8" strokeLinecap="round"/>
      <line x1="34" y1="48" x2="35" y2="56" stroke={color} strokeWidth="1.8" strokeLinecap="round"/>
      {/* feet */}
      <path d="M24 56 L30 56 M32 56 L38 56" stroke={color} strokeWidth="1.6" strokeLinecap="round"/>

      {/* body silhouette — single path: tail + body + neck + head + long beak */}
      <path d="
        M 6 38
        L 14 34
        L 18 36
        C 16 28, 22 22, 30 22
        C 32 18, 36 16, 40 17
        L 60 23
        L 42 25
        C 44 28, 44 30, 42 32
        C 50 32, 54 38, 52 44
        C 48 50, 38 50, 30 49
        C 22 49, 16 47, 12 44
        L 6 38
        Z
      " fill={color}/>

      {/* wing crease — subtle darker overlay on body */}
      <path d="M22 34 C 30 32, 42 34, 48 40 C 42 46, 30 46, 22 42 Z"
        fill="#000" fillOpacity="0.25"/>

      {/* eye — small pale dot */}
      <circle cx="40" cy="22" r="1.4" fill="#F5F0E8"/>
      <circle cx="40.2" cy="22.2" r="0.7" fill="#1A1614"/>
    </svg>
  );
};

// Sloem wordmark/logo
const SloemMark = ({ color = '#1A1614', size = 11 }) => (
  <span style={{
    fontFamily: FONTS.sans,
    fontSize: size, fontWeight: 600,
    letterSpacing: 2.5, textTransform: 'uppercase',
    color,
  }}>SLOEM</span>
);

Object.assign(window, { THEME, FONTS, Icon, Raven, SloemMark });
