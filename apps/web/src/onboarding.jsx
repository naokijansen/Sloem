// Sloem — onboarding flow (welcome, what to expect, taste sample, taste calibration, notifications)
const OnboardingDots = ({ count, current, theme }) => (
  <div style={{ display: 'flex', gap: 7, justifyContent: 'center' }}>
    {Array.from({ length: count }).map((_, i) => (
      <div key={i} style={{
        width: 5, height: 5, borderRadius: 5,
        background: i === current ? theme.ink : theme.faint,
        opacity: i === current ? 1 : 0.4,
      }}/>
    ))}
  </div>
);

const PrimaryBtn = ({ children, onClick, theme, ghost }) => (
  <button onClick={onClick} style={{
    width: '100%', padding: '15px 24px',
    background: ghost ? 'transparent' : theme.accent,
    color: ghost ? theme.muted : '#fff',
    border: ghost ? 'none' : 'none',
    borderRadius: 100,
    fontFamily: FONTS.sans, fontSize: 14, fontWeight: 500, letterSpacing: 0.3,
    cursor: 'pointer',
  }}>{children}</button>
);

// Welcome — Sloem mark, tagline
const OnbWelcome = ({ onNext, theme }) => (
  <div style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: '0 32px 32px' }}>
    <div style={{ paddingTop: 14 }}>
      <OnboardingDots count={5} current={0} theme={theme}/>
    </div>
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'flex-start', paddingBottom: 80 }}>
      <div style={{ marginBottom: 56, alignSelf: 'center' }}>
        <Raven size={52} color={theme.ink}/>
      </div>
      <h1 style={{
        fontFamily: FONTS.serif, fontWeight: 600,
        fontSize: 38, lineHeight: 1.1, letterSpacing: -0.5,
        color: theme.ink, marginBottom: 18,
      }}>One poem,<br/>every morning.</h1>
      <p style={{
        fontFamily: FONTS.sans, fontSize: 14, lineHeight: 1.55,
        color: theme.muted, maxWidth: 280,
      }}>No feed. No noise. Just one carefully chosen poem, waiting for you each day.</p>
    </div>
    <PrimaryBtn theme={theme} onClick={onNext}>Get started</PrimaryBtn>
  </div>
);

// What to expect — stack of cards illustration
const OnbExpect = ({ onNext, onBack, theme }) => (
  <div style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: '0 32px 32px' }}>
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: 6 }}>
      <button onClick={onBack} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 4 }}>
        <Icon name="chevron-left" size={20} color={theme.ink} strokeWidth={1.5}/>
      </button>
      <OnboardingDots count={5} current={1} theme={theme}/>
      <button onClick={onNext} style={{
        background: 'none', border: 'none', cursor: 'pointer',
        fontFamily: FONTS.sans, fontSize: 12, color: theme.muted,
        letterSpacing: 1.5, fontWeight: 600,
      }}>SKIP</button>
    </div>
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center', paddingBottom: 60 }}>
      {/* Stacked cards illustration */}
      <div style={{ position: 'relative', height: 140, marginBottom: 48, alignSelf: 'center', width: 160 }}>
        <div style={{ position: 'absolute', top: 12, left: 36, width: 88, height: 110, background: theme.surface, borderRadius: 8, transform: 'rotate(-6deg)', boxShadow: theme.cardShadow }}/>
        <div style={{ position: 'absolute', top: 6, left: 44, width: 88, height: 110, background: theme.surface, borderRadius: 8, transform: 'rotate(2deg)', boxShadow: theme.cardShadow }}/>
        <div style={{ position: 'absolute', top: 0, left: 38, width: 88, height: 110, background: theme.cardBg, borderRadius: 8, boxShadow: theme.cardShadow }}/>
      </div>
      <h1 style={{
        fontFamily: FONTS.serif, fontWeight: 600,
        fontSize: 30, lineHeight: 1.15, letterSpacing: -0.4,
        color: theme.ink, marginBottom: 14,
      }}>A poem a day</h1>
      <p style={{
        fontFamily: FONTS.sans, fontSize: 14, lineHeight: 1.6,
        color: theme.muted, maxWidth: 300,
      }}>Each morning, Sloem delivers one curated poem. Read it, sit with it, save it. Come back tomorrow for the next one.</p>
    </div>
    <PrimaryBtn theme={theme} onClick={onNext}>Sounds good</PrimaryBtn>
  </div>
);

// Taste calibration — 6 forced-choice axes
const OnbTaste = ({ onNext, onBack, theme, onChoose }) => {
  const [step, setStep] = React.useState(0);
  const axis = TASTE_AXES[step];
  const isLast = step === TASTE_AXES.length - 1;
  const choose = (which) => {
    onChoose(axis.id, which === 'a' ? -0.85 : 0.85);
    if (isLast) onNext();
    else setStep(s => s + 1);
  };
  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: '0 32px 32px' }}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: 6 }}>
        <button onClick={() => step === 0 ? onBack() : setStep(s => s - 1)} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 4 }}>
          <Icon name="chevron-left" size={20} color={theme.ink} strokeWidth={1.5}/>
        </button>
        <OnboardingDots count={5} current={2} theme={theme}/>
        <button onClick={onNext} style={{
          background: 'none', border: 'none', cursor: 'pointer',
          fontFamily: FONTS.sans, fontSize: 12, color: theme.muted,
          letterSpacing: 1.5, fontWeight: 600,
        }}>SKIP</button>
      </div>

      <div style={{ paddingTop: 32 }}>
        {/* Mini progress through axes */}
        <div style={{ display: 'flex', gap: 4, marginBottom: 32 }}>
          {TASTE_AXES.map((_, i) => (
            <div key={i} style={{
              flex: 1, height: 2, borderRadius: 2,
              background: i <= step ? theme.accent : theme.surface,
            }}/>
          ))}
        </div>

        <div style={{
          fontFamily: FONTS.sans, fontSize: 11, fontWeight: 600,
          letterSpacing: 1.8, textTransform: 'uppercase',
          color: theme.faint, marginBottom: 14,
        }}>Calibrating your taste &nbsp;·&nbsp; {step + 1} of {TASTE_AXES.length}</div>

        <h1 style={{
          fontFamily: FONTS.serif, fontWeight: 600,
          fontSize: 26, lineHeight: 1.2, letterSpacing: -0.3,
          color: theme.ink, marginBottom: 8,
        }}>Where do you sit, today?</h1>
        <p style={{
          fontFamily: FONTS.sans, fontSize: 13, lineHeight: 1.5,
          color: theme.muted, marginBottom: 28,
        }}>Pick the one that calls more — there's no wrong answer.</p>
      </div>

      <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: 12, justifyContent: 'center', paddingBottom: 24 }}>
        {[
          { label: axis.a, prompt: axis.promptA, side: 'a' },
          { label: axis.b, prompt: axis.promptB, side: 'b' },
        ].map(opt => (
          <button key={opt.side} onClick={() => choose(opt.side)} style={{
            background: theme.cardBg,
            border: `1px solid ${theme.border}`,
            borderRadius: 14,
            padding: '22px 22px',
            textAlign: 'left',
            cursor: 'pointer',
            boxShadow: theme.cardShadow,
            display: 'flex', flexDirection: 'column', gap: 4,
          }}>
            <div style={{
              fontFamily: FONTS.serif, fontSize: 22, fontWeight: 600,
              color: theme.ink, letterSpacing: -0.2,
            }}>{opt.label}</div>
            <div style={{
              fontFamily: FONTS.sans, fontSize: 13,
              color: theme.muted,
            }}>{opt.prompt}</div>
          </button>
        ))}
      </div>
    </div>
  );
};

// Taste sample card preview
const OnbTaste2 = ({ onNext, onBack, theme }) => (
  <div style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: '0 32px 32px' }}>
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: 6 }}>
      <button onClick={onBack} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 4 }}>
        <Icon name="chevron-left" size={20} color={theme.ink} strokeWidth={1.5}/>
      </button>
      <OnboardingDots count={5} current={3} theme={theme}/>
      <button onClick={onNext} style={{
        background: 'none', border: 'none', cursor: 'pointer',
        fontFamily: FONTS.sans, fontSize: 12, color: theme.muted,
        letterSpacing: 1.5, fontWeight: 600,
      }}>SKIP</button>
    </div>
    <div style={{ paddingTop: 36, paddingBottom: 28 }}>
      <h1 style={{
        fontFamily: FONTS.serif, fontWeight: 600,
        fontSize: 28, lineHeight: 1.2, letterSpacing: -0.4,
        color: theme.ink, marginBottom: 6,
      }}>Here's what's<br/>waiting for you</h1>
    </div>
    <div style={{ alignSelf: 'center' }}>
      {/* Sample poem card */}
      <div style={{
        width: 260, background: theme.cardBg, borderRadius: 14,
        padding: '20px 22px 18px', boxShadow: theme.cardShadow,
      }}>
        <div style={{
          fontFamily: FONTS.sans, fontSize: 9, fontWeight: 600,
          letterSpacing: 2, textTransform: 'uppercase',
          color: theme.faint, marginBottom: 12,
        }}>February 26, 2026</div>
        <div style={{
          fontFamily: FONTS.serif, fontSize: 18, fontWeight: 600,
          color: theme.ink, marginBottom: 3, letterSpacing: -0.2,
        }}>The Road Not Taken</div>
        <div style={{
          fontFamily: FONTS.sans, fontSize: 12,
          color: theme.muted, marginBottom: 14,
        }}>Robert Frost</div>
        <div style={{
          fontFamily: FONTS.serif, fontSize: 13, lineHeight: 1.7,
          fontStyle: 'italic', color: theme.poemQuote,
          borderLeft: `2px solid ${theme.amber}`,
          paddingLeft: 12, marginBottom: 14,
        }}>
          Two roads diverged in a yellow<br/>wood,<br/>
          And sorry I could not travel both
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span style={{ fontFamily: FONTS.sans, fontSize: 11, color: theme.accent, fontWeight: 500 }}>Read poem →</span>
          <Icon name="heart" size={16} color={theme.amber} strokeWidth={1.5}/>
        </div>
      </div>
    </div>
    <div style={{ flex: 1 }}/>
    <PrimaryBtn theme={theme} onClick={onNext}>I'm in</PrimaryBtn>
  </div>
);

// Notifications
const OnbNotif = ({ onDone, onBack, theme }) => (
  <div style={{ flex: 1, display: 'flex', flexDirection: 'column', padding: '0 32px 32px' }}>
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: 6 }}>
      <button onClick={onBack} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 4 }}>
        <Icon name="chevron-left" size={20} color={theme.ink} strokeWidth={1.5}/>
      </button>
      <OnboardingDots count={5} current={4} theme={theme}/>
      <span style={{ width: 28 }}/>
    </div>
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center', paddingBottom: 80 }}>
      <div style={{ marginBottom: 44, alignSelf: 'center' }}>
        <Icon name="bell" size={42} color={theme.ink} strokeWidth={1.2}/>
      </div>
      <h1 style={{
        fontFamily: FONTS.serif, fontWeight: 600,
        fontSize: 28, lineHeight: 1.2, letterSpacing: -0.4,
        color: theme.ink, marginBottom: 16,
      }}>Don't miss your poem</h1>
      <p style={{
        fontFamily: FONTS.sans, fontSize: 14, lineHeight: 1.6,
        color: theme.muted, maxWidth: 300,
      }}>Allow notifications and Sloem will let you know when your daily poem is ready. You can change this anytime.</p>
    </div>
    <PrimaryBtn theme={theme} onClick={onDone}>Allow notifications</PrimaryBtn>
    <div style={{ height: 12 }}/>
    <button onClick={onDone} style={{
      background: 'transparent', border: 'none', cursor: 'pointer',
      fontFamily: FONTS.sans, fontSize: 13, color: theme.muted,
      padding: '8px 0',
    }}>Maybe later</button>
  </div>
);

const Onboarding = ({ onComplete, theme }) => {
  const [step, setStep] = React.useState(0);
  const [profile, setProfile] = React.useState(defaultTasteProfile);
  const next = () => setStep(s => s + 1);
  const back = () => setStep(s => Math.max(0, s - 1));
  const chooseTaste = (axis, value) => setProfile(prev => ({ ...prev, [axis]: value }));
  const finish = () => onComplete(profile);
  const screens = [
    <OnbWelcome key="w" onNext={next} theme={theme}/>,
    <OnbExpect key="e" onNext={next} onBack={back} theme={theme}/>,
    <OnbTaste key="t" onNext={next} onBack={back} theme={theme} onChoose={chooseTaste}/>,
    <OnbTaste2 key="t2" onNext={next} onBack={back} theme={theme}/>,
    <OnbNotif key="n" onDone={finish} onBack={back} theme={theme}/>,
  ];
  return screens[step] || screens[0];
};

Object.assign(window, { Onboarding });
