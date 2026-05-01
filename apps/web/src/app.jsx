// Sloem — main app shell
const { useState, useEffect } = React;

const TWEAKS = /*EDITMODE-BEGIN*/{
  "isPaid": false,
  "darkMode": false,
  "fontSize": 17,
  "skipOnboarding": false
}/*EDITMODE-END*/;

const App = ({ tweak, setTweak }) => {
  const dark = tweak.darkMode;
  const theme = dark ? THEME.dark : THEME.light;

  // Persistent state
  const [onboarded, setOnboarded] = useState(() => {
    if (tweak.skipOnboarding) return true;
    return localStorage.getItem('sloem.onboarded') === '1';
  });
  const [tab, setTab] = useState('today');
  const [savedIds, setSavedIds] = useState(() => {
    try {
      const saved = JSON.parse(localStorage.getItem('sloem.saved') || '["road-not-taken","ozymandias","she-walks"]');
      return new Set(saved);
    } catch { return new Set(['road-not-taken','ozymandias','she-walks']); }
  });
  const [notes, setNotes] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem('sloem.notes') || '{}');
    } catch { return {}; }
  });
  const [openPoemId, setOpenPoemId] = useState(null);
  const [tasteProfile, setTasteProfile] = useState(() => {
    try {
      return { ...defaultTasteProfile(), ...JSON.parse(localStorage.getItem('sloem.tasteProfile') || '{}') };
    } catch { return defaultTasteProfile(); }
  });
  const [notificationTime, setNotificationTime] = useState(() => localStorage.getItem('sloem.notificationTime') || '08:00');

  const history = React.useMemo(() => buildReadingHistory(tasteProfile, tweak.isPaid ? 30 : 7), [tasteProfile, tweak.isPaid]);
  const todayEntry = history[0];
  const todayPoemId = todayEntry?.poemId || poemForDay(daysSinceEpoch(new Date()), tasteProfile).id;

  useEffect(() => {
    localStorage.setItem('sloem.saved', JSON.stringify([...savedIds]));
  }, [savedIds]);
  useEffect(() => {
    localStorage.setItem('sloem.notes', JSON.stringify(notes));
  }, [notes]);
  useEffect(() => {
    localStorage.setItem('sloem.tasteProfile', JSON.stringify(tasteProfile));
  }, [tasteProfile]);
  useEffect(() => {
    localStorage.setItem('sloem.notificationTime', notificationTime);
  }, [notificationTime]);

  const toggleSave = (id) => {
    setSavedIds(prev => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id); else next.add(id);
      return next;
    });
  };
  const saveNote = (id, text) => {
    setNotes(prev => {
      const next = { ...prev };
      if (text) next[id] = text; else delete next[id];
      return next;
    });
  };
  const totalNotes = Object.keys(notes).length;

  const completeOnboarding = (profile) => {
    setTasteProfile(profile || defaultTasteProfile());
    localStorage.setItem('sloem.onboarded', '1');
    setOnboarded(true);
    setOpenPoemId(poemForDay(daysSinceEpoch(new Date()), profile || defaultTasteProfile()).id);
  };

  const resetOnboarding = () => {
    localStorage.removeItem('sloem.onboarded');
    setOnboarded(false);
  };

  const onUnlock = () => setTweak('isPaid', true);

  // Render content
  let content;
  if (!onboarded) {
    content = <Onboarding onComplete={completeOnboarding} theme={theme}/>;
  } else if (openPoemId) {
    content = (
      <DailyPoem
        poem={POEM_BY_ID[openPoemId]}
        dateLabel={friendlyDate((history.find(entry => entry.poemId === openPoemId) || todayEntry)?.date || dateKey(new Date()))}
        theme={theme}
        fontSize={tweak.fontSize}
        isSaved={savedIds.has(openPoemId)}
        onToggleSave={() => toggleSave(openPoemId)}
        note={notes[openPoemId]}
        onSaveNote={(text) => saveNote(openPoemId, text)}
        isPaid={tweak.isPaid}
        totalNotes={totalNotes}
        onUnlock={onUnlock}
        onArchive={() => { setOpenPoemId(null); setTab('calendar'); }}
        onClose={() => setOpenPoemId(null)}/>
    );
  } else {
    let screen;
    if (tab === 'today') {
      screen = (
        <HomeFeed theme={theme}
          history={history}
          todayPoemId={todayPoemId}
          savedIds={savedIds}
          onToggleSave={toggleSave}
          onOpenPoem={setOpenPoemId}
          onGoCalendar={() => setTab('calendar')}/>
      );
    } else if (tab === 'calendar') {
      screen = (
        <Calendar theme={theme}
          isPaid={tweak.isPaid}
          history={history}
          onUnlock={onUnlock}
          savedIds={savedIds}
          onToggleSave={toggleSave}
          onOpenPoem={setOpenPoemId}/>
      );
    } else if (tab === 'kept') {
      screen = (
        <Kept theme={theme}
          isPaid={tweak.isPaid}
          savedIds={savedIds}
          notes={notes}
          onOpenPoem={setOpenPoemId}
          onUnlock={onUnlock}/>
      );
    } else if (tab === 'profile') {
      screen = (
        <Profile theme={theme}
          isPaid={tweak.isPaid}
          dark={dark}
          notesCount={totalNotes}
          savedCount={savedIds.size}
          notificationTime={notificationTime}
          tasteProfile={tasteProfile}
          onUnlock={onUnlock}
          onNotificationTime={setNotificationTime}
          onTasteProfile={setTasteProfile}
          onResetOnboarding={resetOnboarding}
          onToggleDark={() => setTweak('darkMode', !dark)}/>
      );
    }
    content = (
      <>
        <div style={{ height: 56 }}/>
        {screen}
        <TabBar active={tab} onChange={setTab} theme={theme}/>
      </>
    );
  }

  return (
    <div style={{
      width: '100%', height: '100%', position: 'relative',
      background: theme.bg, overflow: 'hidden',
      display: 'flex', flexDirection: 'column',
    }}>
      {content}
    </div>
  );
};

// Stage with iPhone bezel
const Stage = () => {
  const [tweak, setTweak] = useTweaks(TWEAKS);
  const dark = tweak.darkMode;

  return (
    <div style={{
      minHeight: '100vh',
      background: dark ? '#0E0B0A' : '#C4BBAE',
      display: 'flex', alignItems: 'center', justifyContent: 'center',
      padding: 32,
      transition: 'background 0.3s',
    }}>
      <div style={{
        width: 390, height: 844,
        borderRadius: 54, overflow: 'hidden',
        position: 'relative',
        background: dark ? '#1A1614' : '#F5F0E8',
        boxShadow: '0 40px 80px rgba(0,0,0,0.25), 0 0 0 1px rgba(0,0,0,0.12)',
      }}>
        {/* dynamic island */}
        <div style={{
          position: 'absolute', top: 11, left: '50%', transform: 'translateX(-50%)',
          width: 126, height: 37, borderRadius: 24, background: '#000', zIndex: 100,
        }}/>
        {/* status bar */}
        <div style={{ position: 'absolute', top: 0, left: 0, right: 0, zIndex: 90 }}>
          <IOSStatusBar dark={dark}/>
        </div>
        <App tweak={tweak} setTweak={setTweak}/>
        {/* home indicator */}
        <div style={{
          position: 'absolute', bottom: 8, left: 0, right: 0, zIndex: 100,
          display: 'flex', justifyContent: 'center', pointerEvents: 'none',
        }}>
          <div style={{
            width: 139, height: 5, borderRadius: 100,
            background: dark ? 'rgba(255,255,255,0.6)' : 'rgba(0,0,0,0.25)',
          }}/>
        </div>
      </div>
      <SloemTweaks tweak={tweak} setTweak={setTweak}/>
    </div>
  );
};

const SloemTweaks = ({ tweak, setTweak }) => {
  return (
    <TweaksPanel title="Tweaks">
      <TweakSection title="Account">
        <TweakToggle label="Paid tier" value={tweak.isPaid} onChange={v => setTweak('isPaid', v)}/>
      </TweakSection>
      <TweakSection title="Appearance">
        <TweakToggle label="Night reading (dark)" value={tweak.darkMode} onChange={v => setTweak('darkMode', v)}/>
        <TweakSlider label="Poem font size" value={tweak.fontSize} min={14} max={22} step={1}
          onChange={v => setTweak('fontSize', v)}/>
      </TweakSection>
      <TweakSection title="Flow">
        <TweakToggle label="Skip onboarding on load" value={tweak.skipOnboarding} onChange={v => setTweak('skipOnboarding', v)}/>
        <TweakButton label="Reset onboarding" onClick={() => {
          localStorage.removeItem('sloem.onboarded');
          location.reload();
        }}/>
        <TweakButton label="Clear saved poems" onClick={() => {
          localStorage.removeItem('sloem.saved');
          location.reload();
        }}/>
      </TweakSection>
    </TweaksPanel>
  );
};

ReactDOM.createRoot(document.getElementById('root')).render(<Stage/>);
