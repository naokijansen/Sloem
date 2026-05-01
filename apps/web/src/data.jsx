// Sloem — poem data, taste axes, helpers
const POEMS = [
  {
    id: 'road-not-taken', title: 'The Road Not Taken', poet: 'Robert Frost', year: 1916,
    tags: { mood: -0.8, tone: 0.1, voice: 0.4, time: 0.8, world: 0.1, gaze: -0.4 },
    lines: [
      'Two roads diverged in a yellow wood,',
      'And sorry I could not travel both',
      'And be one traveler, long I stood',
      'And looked down one as far as I could',
      'To where it bent in the undergrowth;',
      '',
      'Then took the other, as just as fair,',
      'And having perhaps the better claim,',
      'Because it was grassy and wanted wear;',
      'Though as for that the passing there',
      'Had worn them really about the same,',
      '',
      'And both that morning equally lay',
      'In leaves no step had trodden black.',
      'Oh, I kept the first for another day!',
      'Yet knowing how way leads on to way,',
      'I doubted if I should ever come back.',
    ],
  },
  {
    id: 'ozymandias', title: 'Ozymandias', poet: 'Percy Bysshe Shelley', year: 1818,
    tags: { mood: -0.2, tone: -0.5, voice: 0.5, time: 0.9, world: 0.2, gaze: 0.8 },
    lines: [
      'I met a traveller from an antique land,',
      'Who said — "Two vast and trunkless legs of stone',
      'Stand in the desert… Near them, on the sand,',
      'Half sunk a shattered visage lies, whose frown,',
      'And wrinkled lip, and sneer of cold command,',
      'Tell that its sculptor well those passions read',
      'Which yet survive, stamped on these lifeless things,',
      'The hand that mocked them, and the heart that fed:',
    ],
  },
  {
    id: 'she-walks', title: 'She Walks in Beauty', poet: 'Lord Byron', year: 1814,
    tags: { mood: -0.1, tone: 0.7, voice: 0.2, time: 0.8, world: 0.3, gaze: 0.2 },
    lines: [
      'She walks in beauty, like the night',
      'Of cloudless climes and starry skies;',
      'And all that\u2019s best of dark and bright',
      'Meet in her aspect and her eyes;',
      'Thus mellowed to that tender light',
      'Which heaven to gaudy day denies.',
    ],
  },
  {
    id: 'if', title: 'If—', poet: 'Rudyard Kipling', year: 1910,
    tags: { mood: 0.6, tone: 0.8, voice: 0.1, time: 0.5, world: 0.1, gaze: -0.2 },
    lines: [
      'If you can keep your head when all about you',
      '   Are losing theirs and blaming it on you,',
      'If you can trust yourself when all men doubt you,',
      '   But make allowance for their doubting too;',
      'If you can wait and not be tired by waiting,',
      '   Or being lied about, don\u2019t deal in lies,',
    ],
  },
  {
    id: 'do-not-go-gentle', title: 'Do Not Go Gentle', poet: 'Dylan Thomas', year: 1947,
    tags: { mood: 0.1, tone: 0.9, voice: -0.2, time: -0.3, world: 0.4, gaze: 0.2 },
    lines: [
      'Do not go gentle into that good night,',
      'Old age should burn and rave at close of day;',
      'Rage, rage against the dying of the light.',
    ],
  },
  {
    id: 'annabel-lee', title: 'Annabel Lee', poet: 'Edgar Allan Poe', year: 1849,
    tags: { mood: -0.7, tone: -0.7, voice: 0.6, time: 0.9, world: 0.5, gaze: -0.4 },
    lines: [
      'It was many and many a year ago,',
      '   In a kingdom by the sea,',
      'That a maiden there lived whom you may know',
      '   By the name of Annabel Lee;',
    ],
  },
  {
    id: 'love-song', title: 'The Love Song of J. Alfred Prufrock', poet: 'T. S. Eliot', year: 1915,
    tags: { mood: -0.8, tone: -0.5, voice: -0.4, time: -0.2, world: -0.4, gaze: -0.9 },
    lines: [
      'Let us go then, you and I,',
      'When the evening is spread out against the sky',
      'Like a patient etherized upon a table;',
    ],
  },
  {
    id: 'stopping-by-woods', title: 'Stopping by Woods on a Snowy Evening', poet: 'Robert Frost', year: 1923,
    tags: { mood: -0.9, tone: -0.1, voice: 0.8, time: 0.4, world: -0.2, gaze: -0.5 },
    lines: [
      'Whose woods these are I think I know.',
      'His house is in the village though;',
      'He will not see me stopping here',
      'To watch his woods fill up with snow.',
    ],
  },
  {
    id: 'im-nobody', title: 'I\u2019m Nobody! Who are you?', poet: 'Emily Dickinson', year: 1891,
    tags: { mood: -0.6, tone: 0.3, voice: -0.5, time: 0.6, world: -0.3, gaze: -0.8 },
    lines: [
      'I\u2019m Nobody! Who are you?',
      'Are you — Nobody — too?',
      'Then there\u2019s a pair of us!',
      'Don\u2019t tell! they\u2019d advertise.',
    ],
  },
  {
    id: 'tyger', title: 'The Tyger', poet: 'William Blake', year: 1794,
    tags: { mood: 0.2, tone: 0.7, voice: 0.5, time: 1, world: 0.8, gaze: 0.9 },
    lines: [
      'Tyger Tyger, burning bright,',
      'In the forests of the night;',
      'What immortal hand or eye,',
      'Could frame thy fearful symmetry?',
    ],
  },
  {
    id: 'hope', title: 'Hope is the thing with feathers', poet: 'Emily Dickinson', year: 1891,
    tags: { mood: -0.2, tone: 0.8, voice: -0.1, time: 0.6, world: 0.7, gaze: -0.5 },
    lines: [
      '"Hope" is the thing with feathers —',
      'That perches in the soul —',
      'And sings the tune without the words —',
      'And never stops — at all —',
    ],
  },
  {
    id: 'when-i-have-fears', title: 'When I Have Fears', poet: 'John Keats', year: 1818,
    tags: { mood: -0.7, tone: -0.4, voice: -0.2, time: 0.9, world: 0.2, gaze: -0.8 },
    lines: [
      'When I have fears that I may cease to be',
      '   Before my pen has gleaned my teeming brain,',
      'Before high-pilèd books, in charactery,',
      '   Hold like rich garners the full ripening grain;',
    ],
  },
  {
    id: 'autumn-day', title: 'Autumn Day', poet: 'Rainer Maria Rilke', year: 1902,
    tags: { mood: -0.6, tone: -0.1, voice: 0.7, time: -0.1, world: 0.6, gaze: 0.2 },
    lines: [
      'Lord, it is time. The summer was immense.',
      'Lay your shadow on the sundials,',
      'and on the meadows let the winds go free.',
    ],
  },
  {
    id: 'shropshire', title: 'A Shropshire Lad II', poet: 'A. E. Housman', year: 1896,
    tags: { mood: -0.2, tone: 0.6, voice: 0.9, time: 0.7, world: -0.1, gaze: 0.6 },
    lines: [
      'Loveliest of trees, the cherry now',
      'Is hung with bloom along the bough,',
      'And stands about the woodland ride',
      'Wearing white for Eastertide.',
    ],
  },
];

const TASTE_AXES = [
  { id: 'mood',     a: 'Solitude',    b: 'Community',    promptA: 'Quiet & alone',     promptB: 'Among people' },
  { id: 'tone',     a: 'Melancholy',  b: 'Vitality',     promptA: 'A pensive ache',    promptB: 'A bright pulse' },
  { id: 'voice',    a: 'Abstract',    b: 'Concrete',     promptA: 'Ideas & feelings',  promptB: 'Things you can touch' },
  { id: 'time',     a: 'Modern',      b: 'Classical',    promptA: 'Of our century',    promptB: 'From the canon' },
  { id: 'world',    a: 'Spiritual',   b: 'Secular',      promptA: 'The unseen',        promptB: 'The everyday' },
  { id: 'gaze',     a: 'Inward',      b: 'Outward',      promptA: 'Toward the self',   promptB: 'Toward the world' },
];

// Calendar dot density — used in calendar view to fake reading history
const FEB_2026 = {
  monthName: 'February 2026',
  // Mon-start grid; first row pad shows last days of Jan
  days: 28,
  firstDayOffset: 6, // Feb 1 2026 was Sunday → 6 cells of pad if Mon-start
  // map of day → poem id (poems read on those days)
  read: {
    2: 'tyger', 3: 'hope', 4: 'autumn-day', 5: 'shropshire', 8: 'im-nobody',
    9: 'love-song', 10: 'annabel-lee', 11: 'do-not-go-gentle', 12: 'do-not-go-gentle',
    13: 'when-i-have-fears', 15: 'if', 16: 'stopping-by-woods', 17: 'tyger',
    18: 'she-walks', 19: 'hope', 20: 'autumn-day', 21: 'ozymandias',
    22: 'shropshire', 23: 'road-not-taken', 24: 'tyger', 25: 'ozymandias', 26: 'road-not-taken',
  },
  today: 26,
};

const HOME_FEED = [
  { day: 'Monday',    date: 'February 23', poemId: 'road-not-taken' },
  { day: 'Tuesday',   date: 'February 24', poemId: null, future: true, label: 'Tuesday\u2019s poem arrives tomorrow' },
  { day: 'Wednesday', date: 'February 25', poemId: 'ozymandias' },
  { day: 'Thursday',  date: 'February 26', poemId: 'stopping-by-woods' },
  { day: 'Friday',    date: 'February 27', poemId: null, future: true, label: 'Friday\u2019s poem arrives Friday' },
];

const POEM_BY_ID = Object.fromEntries(POEMS.map(p => [p.id, p]));

const DAY_MS = 24 * 60 * 60 * 1000;
const APP_EPOCH = new Date('2026-02-23T00:00:00');

const clamp = (value, min, max) => Math.max(min, Math.min(max, value));

const dateKey = (date = new Date()) => date.toISOString().slice(0, 10);

const friendlyDate = (iso) => new Date(`${iso}T12:00:00`).toLocaleDateString('en-US', {
  weekday: 'long', month: 'long', day: 'numeric',
});

const daysSinceEpoch = (date = new Date()) => Math.max(0, Math.floor((date - APP_EPOCH) / DAY_MS));

const defaultTasteProfile = () => Object.fromEntries(TASTE_AXES.map(axis => [axis.id, 0]));

const scorePoem = (poem, profile = defaultTasteProfile()) => TASTE_AXES.reduce((score, axis) => {
  const desired = profile[axis.id] || 0;
  const actual = poem.tags?.[axis.id] || 0;
  return score + (1 - Math.abs(desired - actual) / 2);
}, 0);

const poemForDay = (offset, profile = defaultTasteProfile(), excluded = []) => {
  const blocked = new Set(excluded);
  const ranked = POEMS
    .filter(poem => !blocked.has(poem.id))
    .map((poem, index) => ({
      poem,
      score: scorePoem(poem, profile) + (((offset + 3) * (index + 5)) % 11) / 100,
    }))
    .sort((a, b) => b.score - a.score);
  return (ranked[offset % Math.max(1, ranked.length)] || ranked[0] || { poem: POEMS[0] }).poem;
};

const buildReadingHistory = (profile = defaultTasteProfile(), count = 14, today = new Date()) => {
  const todayOffset = daysSinceEpoch(today);
  const start = Math.max(0, todayOffset - count + 1);
  const seen = [];
  return Array.from({ length: todayOffset - start + 1 }).map((_, index) => {
    const offset = start + index;
    const date = new Date(APP_EPOCH.getTime() + offset * DAY_MS);
    const poem = poemForDay(offset, profile, seen);
    seen.push(poem.id);
    return { date: dateKey(date), poemId: poem.id };
  }).reverse();
};

Object.assign(window, {
  POEMS, POEM_BY_ID, TASTE_AXES, FEB_2026, HOME_FEED,
  defaultTasteProfile, poemForDay, buildReadingHistory, friendlyDate, dateKey, daysSinceEpoch, clamp,
});
