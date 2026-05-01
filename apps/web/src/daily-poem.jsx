// Sloem — Daily Poem reading view (fullscreen poem)
const DailyPoem = ({ poem, theme, dateLabel = 'Today', isSaved, onToggleSave, onArchive, onClose, fontSize = 17,
                    note, onSaveNote, isPaid, totalNotes, onUnlock }) => {
  const [scrollY, setScrollY] = React.useState(0);
  const [noteOpen, setNoteOpen] = React.useState(false);
  const [draft, setDraft] = React.useState(note || '');
  const scrollerRef = React.useRef(null);
  React.useEffect(() => {
    const el = scrollerRef.current;
    if (!el) return;
    const onScroll = () => setScrollY(el.scrollTop);
    el.addEventListener('scroll', onScroll);
    return () => el.removeEventListener('scroll', onScroll);
  }, []);
  React.useEffect(() => { setDraft(note || ''); }, [note, poem.id]);

  const headerCompact = scrollY > 80;
  const FREE_LIMIT = 3;
  // can edit if already has note (replacing) OR paid OR under free limit
  const canEdit = !!note || isPaid || totalNotes < FREE_LIMIT;

  return (
    <div style={{ position: 'absolute', inset: 0, background: theme.bg, display: 'flex', flexDirection: 'column', zIndex: 40 }}>
      {/* status spacer */}
      <div style={{ height: 60 }}/>

      {/* top bar — Sloem mark + share */}
      <div style={{
        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        padding: '6px 28px 10px',
      }}>
        <button onClick={onClose} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 4, display: 'flex', alignItems: 'center', gap: 4 }}>
          <Icon name="chevron-left" size={18} color={theme.ink} strokeWidth={1.5}/>
          <SloemMark color={theme.ink} size={11}/>
        </button>
        <button onClick={() => {
          const text = `${poem.title} by ${poem.poet}\n\n${poem.lines.filter(Boolean).slice(0, 4).join('\n')}`;
          if (navigator.share) navigator.share({ title: poem.title, text }).catch(() => {});
          else navigator.clipboard?.writeText(text);
        }} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 4 }}>
          <Icon name="share" size={18} color={theme.ink} strokeWidth={1.4}/>
        </button>
      </div>

      {/* content scroller */}
      <div ref={scrollerRef} style={{ flex: 1, overflowY: 'auto', padding: '20px 32px 120px' }}>
        <div style={{
          fontFamily: FONTS.sans, fontSize: 12,
          color: theme.muted, marginBottom: 6,
        }}>{dateLabel}</div>
        <div style={{
          fontFamily: FONTS.sans, fontSize: 13,
          color: theme.muted, marginBottom: 16,
        }}>{poem.poet}</div>
        <div style={{
          width: 40, height: 1, background: theme.ink, opacity: 0.5,
          marginBottom: 28, transition: 'width 0.3s',
          ...(headerCompact ? { width: 60, opacity: 0.7, height: 2 } : {}),
        }}/>

        <h1 style={{
          fontFamily: FONTS.serif, fontWeight: 600,
          fontSize: 30, lineHeight: 1.18, letterSpacing: -0.4,
          color: theme.ink, marginBottom: 28,
        }}>{poem.title}</h1>

        <div style={{
          fontFamily: FONTS.serif, fontWeight: 400,
          fontSize: fontSize, lineHeight: 1.75,
          color: theme.ink,
          whiteSpace: 'pre-wrap',
        }}>
          {poem.lines.map((line, i) => (
            <div key={i} style={{ minHeight: line ? 'auto' : '1em' }}>{line || '\u00A0'}</div>
          ))}
        </div>

        {/* Note section */}
        {(note || noteOpen) && (
          <div style={{ marginTop: 40, paddingTop: 20, borderTop: `1px solid ${theme.border}` }}>
            <div style={{
              fontFamily: FONTS.sans, fontSize: 10, fontWeight: 600,
              letterSpacing: 1.5, color: theme.faint, marginBottom: 10,
            }}>YOUR NOTE</div>
            {noteOpen ? (
              <div>
                <textarea
                  value={draft}
                  onChange={e => setDraft(e.target.value)}
                  autoFocus
                  placeholder="What did this poem stir in you?"
                  style={{
                    width: '100%', minHeight: 100,
                    background: theme.surface,
                    border: `1px solid ${theme.border}`, borderRadius: 10,
                    padding: '12px 14px',
                    fontFamily: FONTS.serif, fontSize: 14, lineHeight: 1.6,
                    color: theme.ink, resize: 'none', outline: 'none',
                    fontStyle: 'italic',
                  }}/>
                <div style={{ display: 'flex', gap: 8, marginTop: 10, justifyContent: 'flex-end' }}>
                  <button onClick={() => { setDraft(note || ''); setNoteOpen(false); }} style={{
                    background: 'transparent', border: 'none', cursor: 'pointer',
                    fontFamily: FONTS.sans, fontSize: 12, color: theme.muted,
                    padding: '8px 14px',
                  }}>Cancel</button>
                  <button onClick={() => { onSaveNote(draft.trim()); setNoteOpen(false); }} style={{
                    background: theme.accent, color: '#fff', border: 'none', borderRadius: 100,
                    fontFamily: FONTS.sans, fontSize: 12, fontWeight: 500,
                    padding: '8px 18px', cursor: 'pointer',
                  }}>Save note</button>
                </div>
              </div>
            ) : (
              <div onClick={() => setNoteOpen(true)} style={{
                display: 'flex', gap: 12, alignItems: 'flex-start',
                cursor: 'pointer',
              }}>
                <div style={{
                  flex: 1,
                  fontFamily: FONTS.serif, fontSize: 14, lineHeight: 1.7,
                  color: theme.poemQuote, fontStyle: 'italic',
                  paddingLeft: 12, borderLeft: `2px solid ${theme.amber}`,
                }}>{note}</div>
                <Icon name="edit" size={14} color={theme.faint} strokeWidth={1.4}/>
              </div>
            )}
          </div>
        )}

        {/* Add note CTA — when no note yet */}
        {!note && !noteOpen && (
          <div style={{ marginTop: 40 }}>
            {canEdit ? (
              <button onClick={() => setNoteOpen(true)} style={{
                background: 'transparent', border: `1px solid ${theme.border}`,
                borderRadius: 100, padding: '10px 18px',
                fontFamily: FONTS.sans, fontSize: 12, color: theme.muted,
                cursor: 'pointer', display: 'flex', alignItems: 'center', gap: 8,
              }}>
                <Icon name="plus" size={13} color={theme.muted} strokeWidth={1.5}/>
                Add a note
                {!isPaid && <span style={{ color: theme.faint, marginLeft: 4 }}>· {FREE_LIMIT - totalNotes} left</span>}
              </button>
            ) : (
              <div style={{
                background: theme.surface, borderRadius: 12, padding: '14px 16px',
                display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12,
              }}>
                <div style={{ fontFamily: FONTS.sans, fontSize: 12, color: theme.muted, lineHeight: 1.5 }}>
                  You've used your {FREE_LIMIT} free notes. Upgrade to write on every poem.
                </div>
                <button onClick={onUnlock} style={{
                  background: theme.accent, color: '#fff', border: 'none', borderRadius: 100,
                  fontFamily: FONTS.sans, fontSize: 11, fontWeight: 500,
                  padding: '7px 14px', cursor: 'pointer', whiteSpace: 'nowrap',
                }}>Upgrade</button>
              </div>
            )}
          </div>
        )}

        {/* Hint */}
        <div style={{ marginTop: 64, paddingTop: 24, borderTop: `1px solid ${theme.border}` }}>
          <div style={{
            fontFamily: FONTS.sans, fontSize: 11,
            color: theme.faint, letterSpacing: 0.5,
            textAlign: 'center',
          }}>{poem.year ? `First published ${poem.year}` : ''}</div>
        </div>
      </div>

      {/* Bottom action bar — Save / day count / Archive */}
      <div style={{
        position: 'absolute', bottom: 0, left: 0, right: 0,
        padding: '14px 32px 32px',
        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        background: `linear-gradient(to top, ${theme.bg} 60%, ${theme.bg} 80%, transparent 100%)`,
        zIndex: 5,
      }}>
        <button onClick={onToggleSave} style={{
          background: 'none', border: 'none', cursor: 'pointer',
          display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4,
        }}>
          <Icon name="bookmark" size={22}
            color={isSaved ? theme.amber : theme.ink}
            fill={isSaved ? theme.amber : 'none'}
            strokeWidth={1.4}/>
          <span style={{
            fontFamily: FONTS.sans, fontSize: 9, fontWeight: 600,
            letterSpacing: 1.5,
            color: isSaved ? theme.amber : theme.muted,
          }}>{isSaved ? 'KEPT' : 'KEEP'}</span>
        </button>

        <div style={{
          fontFamily: FONTS.sans, fontSize: 10, fontWeight: 500,
          color: theme.faint, letterSpacing: 1.4, textTransform: 'uppercase',
        }}>{poem.year ? `${poem.year}` : 'Today'}</div>

        <button onClick={onArchive} style={{
          background: 'none', border: 'none', cursor: 'pointer',
          display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 4,
        }}>
          <Icon name="calendar" size={22} color={theme.ink} strokeWidth={1.4}/>
          <span style={{
            fontFamily: FONTS.sans, fontSize: 9, fontWeight: 600,
            letterSpacing: 1.5, color: theme.muted,
          }}>ALL DAYS</span>
        </button>
      </div>
    </div>
  );
};

Object.assign(window, { DailyPoem });
