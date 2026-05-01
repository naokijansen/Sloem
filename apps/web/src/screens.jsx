// Sloem — Home feed (week view) + Calendar + Kept

// ─── HOME FEED (Today tab) ─────────────────────────────────
const HomeFeed = ({ theme, onOpenPoem, savedIds, onToggleSave, onGoCalendar, history = [], todayPoemId }) => {
  const entries = history.length ? history : HOME_FEED.filter(entry => entry.poemId).map(entry => ({
    date: entry.date, poemId: entry.poemId, fallbackDay: entry.day,
  }));
  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      {/* Top bar */}
      <div style={{
        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        padding: '14px 28px 8px',
      }}>
        <SloemMark color={theme.ink} size={11}/>
        <button onClick={onGoCalendar} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 4 }}>
          <Icon name="calendar" size={18} color={theme.ink} strokeWidth={1.4}/>
        </button>
      </div>

      <div style={{ flex: 1, overflowY: 'auto', padding: '12px 28px 100px' }}>
        <div style={{
          fontFamily: FONTS.sans, fontSize: 12,
          color: theme.muted, marginBottom: 32,
        }}>{history.length ? 'Your recent poems' : 'Week of 23 Feb'}</div>

        {entries.map((entry, i) => {
          const poem = POEM_BY_ID[entry.poemId];
          if (!poem) return null;
          const isSaved = savedIds.has(poem.id);
          const previewLines = poem.lines.slice(0, 5).filter(l => l);
          const isToday = poem.id === todayPoemId && i === 0;
          const dateLabel = entry.date ? friendlyDate(entry.date) : `${entry.fallbackDay}, ${entry.date}`;

          return (
            <div key={i} onClick={() => onOpenPoem(poem.id)} style={{
              padding: '20px 0 28px',
              borderBottom: `1px solid ${theme.border}`,
              cursor: 'pointer',
              marginBottom: 8,
            }}>
              <div style={{
                fontFamily: FONTS.sans, fontSize: 12,
                color: theme.muted, marginBottom: 4,
              }}>{isToday ? 'Today' : dateLabel}</div>
              <div style={{
                fontFamily: FONTS.sans, fontSize: 12,
                color: theme.muted, marginBottom: 14,
              }}>{poem.poet}</div>
              <div style={{
                width: 28, height: 1, background: theme.ink, opacity: 0.6,
                marginBottom: 20,
              }}/>
              <h2 style={{
                fontFamily: FONTS.serif, fontWeight: 600,
                fontSize: 24, lineHeight: 1.2, letterSpacing: -0.3,
                color: theme.ink, marginBottom: 18,
              }}>{poem.title}</h2>
              <div style={{
                fontFamily: FONTS.serif, fontSize: 15, lineHeight: 1.75,
                color: theme.ink, marginBottom: 18, opacity: 0.92,
              }}>
                {previewLines.map((line, j) => <div key={j}>{line}</div>)}
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end' }}>
                <button onClick={(e) => { e.stopPropagation(); onToggleSave(poem.id); }} style={{
                  background: 'none', border: 'none', cursor: 'pointer', padding: 4,
                }}>
                  <Icon name="bookmark" size={18}
                    color={isSaved ? theme.amber : theme.faint}
                    fill={isSaved ? theme.amber : 'none'}
                    strokeWidth={1.4}/>
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ─── CALENDAR ──────────────────────────────────────────────
const Calendar = ({ theme, isPaid, onUnlock, onOpenPoem, savedIds, onToggleSave }) => {
  const [month, setMonth] = React.useState('feb'); // 'feb' (current) or 'jan' (past)
  const [selectedDay, setSelectedDay] = React.useState(26);
  const data = FEB_2026;

  // build calendar grid (Mon-start)
  const cells = [];
  for (let i = 0; i < data.firstDayOffset; i++) cells.push(null);
  for (let d = 1; d <= data.days; d++) cells.push(d);

  const dayLabels = ['MON', 'TUE', 'WED', 'THU', 'FRI', 'SAT', 'SUN'];

  const showingPast = month === 'jan';
  const showPaywall = showingPast && !isPaid;

  const previewPoem = data.read[selectedDay] ? POEM_BY_ID[data.read[selectedDay]] : null;
  const previewSaved = previewPoem && savedIds.has(previewPoem.id);

  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      {/* Top */}
      <div style={{ display: 'flex', alignItems: 'center', padding: '6px 24px 14px' }}>
        {showingPast && (
          <button onClick={() => setMonth('feb')} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 4 }}>
            <Icon name="chevron-left" size={20} color={theme.ink} strokeWidth={1.5}/>
          </button>
        )}
        <div style={{
          flex: 1,
          fontFamily: FONTS.serif, fontWeight: 600,
          fontSize: 24, letterSpacing: -0.3,
          color: theme.ink, marginLeft: showingPast ? 4 : 0,
        }}>{showingPast ? 'January 2026' : 'February 2026'}</div>
      </div>

      {/* day labels */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', padding: '0 20px', marginBottom: 14 }}>
        {dayLabels.map(d => (
          <div key={d} style={{
            fontFamily: FONTS.sans, fontSize: 9, fontWeight: 600,
            letterSpacing: 1.2, color: theme.faint,
            textAlign: 'center',
          }}>{d}</div>
        ))}
      </div>

      {/* grid */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', padding: '0 20px', gap: '2px 0', position: 'relative' }}>
        {cells.map((d, i) => {
          if (!d) return <div key={i} style={{ height: 38 }}/>;
          const isToday = !showingPast && d === data.today;
          const wasRead = !showingPast && data.read[d];
          // deterministic past-month dots: ~70% read days
          const wasReadPast = showingPast && ((d * 7 + 3) % 10 < 7);
          const dimmed = showPaywall;
          const selected = !showingPast && selectedDay === d;
          const showDot = wasRead || wasReadPast;
          return (
            <button key={i} onClick={() => !dimmed && setSelectedDay(d)}
              style={{
                background: 'none', border: 'none', cursor: dimmed ? 'default' : 'pointer',
                height: 38, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
                position: 'relative', padding: 0,
                opacity: dimmed ? 0.3 : 1,
              }}>
              <div style={{
                width: 28, height: 28, borderRadius: 28,
                display: 'flex', alignItems: 'center', justifyContent: 'center',
                background: isToday ? theme.accent : 'transparent',
                border: selected && !isToday ? `1.5px solid ${theme.ink}` : 'none',
                fontFamily: FONTS.sans, fontSize: 13,
                color: isToday ? '#fff' : theme.ink,
                fontWeight: isToday || selected ? 600 : 400,
                transition: 'border-color 0.15s',
              }}>{d}</div>
              {showDot && (
                <div style={{
                  width: 3, height: 3, borderRadius: 3,
                  background: isToday ? '#fff' : theme.ink,
                  marginTop: 2,
                  position: 'absolute', bottom: 4,
                }}/>
              )}
            </button>
          );
        })}
      </div>

      {/* Month nav */}
      <div style={{
        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
        padding: '20px 28px 16px',
      }}>
        {showingPast ? (
          <>
            <span/>
            <button onClick={() => setMonth('feb')} style={{
              background: 'none', border: 'none', cursor: 'pointer',
              fontFamily: FONTS.sans, fontSize: 11, color: theme.muted,
              display: 'flex', alignItems: 'center', gap: 6, fontWeight: 500,
            }}>
              February 2026
              <Icon name="chevron-right" size={12} color={theme.muted} strokeWidth={1.6}/>
            </button>
          </>
        ) : (
          <>
            <button onClick={() => setMonth('jan')} style={{
              background: 'none', border: 'none', cursor: 'pointer',
              fontFamily: FONTS.sans, fontSize: 11, color: theme.muted,
              display: 'flex', alignItems: 'center', gap: 6, fontWeight: 500,
            }}>
              <Icon name="chevron-left" size={12} color={theme.muted} strokeWidth={1.6}/>
              January 2026
              {!isPaid && <Icon name="lock" size={11} color={theme.muted} strokeWidth={1.6}/>}
            </button>
            <span/>
          </>
        )}
      </div>

      {/* Bottom card area */}
      <div style={{ flex: 1, padding: '0 24px 100px', overflowY: 'auto', position: 'relative' }}>
        {showPaywall ? (
          <PaywallCard theme={theme} onUnlock={onUnlock} onClose={() => setMonth('feb')}/>
        ) : previewPoem ? (
          <div onClick={() => onOpenPoem(previewPoem.id)} style={{
            background: theme.cardBg, borderRadius: 12,
            padding: '20px 22px',
            boxShadow: theme.cardShadow, cursor: 'pointer',
          }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
              <div style={{ flex: 1 }}>
                <div style={{
                  fontFamily: FONTS.sans, fontSize: 11,
                  color: theme.muted, marginBottom: 6,
                }}>February {selectedDay}, 2026 · {previewPoem.poet}</div>
                <div style={{
                  fontFamily: FONTS.serif, fontWeight: 600,
                  fontSize: 19, lineHeight: 1.2, letterSpacing: -0.2,
                  color: theme.ink, marginBottom: 14,
                }}>{previewPoem.title}</div>
              </div>
              <button onClick={(e) => { e.stopPropagation(); onToggleSave(previewPoem.id); }} style={{
                background: 'none', border: 'none', cursor: 'pointer', padding: 4, marginTop: -4,
              }}>
                <Icon name="bookmark" size={16}
                  color={previewSaved ? theme.amber : theme.faint}
                  fill={previewSaved ? theme.amber : 'none'} strokeWidth={1.4}/>
              </button>
            </div>
            <div style={{
              fontFamily: FONTS.serif, fontSize: 14, lineHeight: 1.7,
              color: theme.ink, opacity: 0.92,
            }}>
              {previewPoem.lines.slice(0, 2).filter(l => l).map((l, i) => <div key={i}>{l}</div>)}
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
};

const PaywallCard = ({ theme, onUnlock, onClose }) => (
  <div style={{
    background: theme.cardBg, borderRadius: 14,
    padding: '28px 28px 22px',
    boxShadow: theme.cardShadow,
    textAlign: 'center',
  }}>
    <div style={{ marginBottom: 14, display: 'flex', justifyContent: 'center' }}>
      <Raven size={28} color={theme.ink}/>
    </div>
    <div style={{
      fontFamily: FONTS.serif, fontWeight: 600,
      fontSize: 19, color: theme.ink, marginBottom: 8, letterSpacing: -0.2,
    }}>Your poem diary</div>
    <p style={{
      fontFamily: FONTS.sans, fontSize: 13, lineHeight: 1.55,
      color: theme.muted, marginBottom: 20, maxWidth: 240, marginLeft: 'auto', marginRight: 'auto',
    }}>Every poem you've ever received, waiting for you. Upgrade to unlock your full history.</p>
    <button onClick={onUnlock} style={{
      width: '100%', padding: '13px 24px', maxWidth: 240,
      background: theme.accent, color: '#fff',
      border: 'none', borderRadius: 100,
      fontFamily: FONTS.sans, fontSize: 14, fontWeight: 500, letterSpacing: 0.3,
      cursor: 'pointer', marginBottom: 6,
    }}>Unlock full archive</button>
    <button onClick={onClose} style={{
      background: 'transparent', border: 'none', cursor: 'pointer',
      fontFamily: FONTS.sans, fontSize: 12, color: theme.muted, padding: '8px',
    }}>Maybe later</button>
  </div>
);

// ─── KEPT ─────────────────────────────────────────────────
const Kept = ({ theme, isPaid, savedIds, notes = {}, onOpenPoem, onUnlock }) => {
  const FREE_LIMIT = 5;
  const [query, setQuery] = React.useState('');
  const savedList = POEMS.filter(p => savedIds.has(p.id));
  const overFree = !isPaid && savedList.length >= FREE_LIMIT;
  const searched = savedList.filter(p => {
    const haystack = `${p.title} ${p.poet} ${(notes[p.id] || '')}`.toLowerCase();
    return haystack.includes(query.trim().toLowerCase());
  });
  const visible = isPaid ? searched : searched.slice(0, FREE_LIMIT);

  // fake dates
  const datesFor = ['Feb 26', 'Feb 21', 'Feb 18', 'Feb 15', 'Feb 12', 'Feb 9', 'Feb 6'];

  return (
    <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '6px 28px 14px' }}>
        <h1 style={{
          fontFamily: FONTS.serif, fontWeight: 600,
          fontSize: 28, letterSpacing: -0.3, color: theme.ink,
        }}>Kept</h1>
        {!isPaid && (
          <span style={{
            fontFamily: FONTS.sans, fontSize: 11,
            color: theme.muted, whiteSpace: 'nowrap',
          }}>{savedList.length} of {FREE_LIMIT}</span>
        )}
      </div>

      <div style={{ flex: 1, overflowY: 'auto', padding: '4px 28px 100px' }}>
        {/* search bar (paid only) */}
        {isPaid && (
          <div style={{
            display: 'flex', alignItems: 'center', gap: 8,
            background: theme.surface, borderRadius: 10,
            padding: '10px 14px', marginBottom: 18,
          }}>
            <Icon name="search" size={14} color={theme.faint} strokeWidth={1.4}/>
            <input value={query} onChange={e => setQuery(e.target.value)} placeholder="Search your kept poems"
              style={{
                flex: 1, background: 'transparent', border: 'none', outline: 'none',
                fontFamily: FONTS.sans, fontSize: 13, color: theme.ink,
              }}/>
          </div>
        )}

        {visible.length === 0 ? (
          <div style={{
            fontFamily: FONTS.sans, fontSize: 13,
            color: theme.muted, fontStyle: 'italic',
            textAlign: 'center', padding: '60px 20px',
          }}>Tap the heart on a poem to keep it here.</div>
        ) : visible.map((p, i) => (
          <div key={p.id} onClick={() => onOpenPoem(p.id)} style={{
            display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start',
            padding: '16px 0', cursor: 'pointer',
            borderBottom: i < visible.length - 1 ? `1px solid ${theme.border}` : 'none',
          }}>
            <div style={{ flex: 1 }}>
              <div style={{
                fontFamily: FONTS.serif, fontSize: 16, fontWeight: 600,
                color: theme.ink, marginBottom: 3, letterSpacing: -0.1,
                display: 'flex', alignItems: 'center', gap: 8,
              }}>
                {p.title}
                {notes[p.id] && (
                  <span title="Has a note" style={{ display: 'inline-flex' }}>
                    <Icon name="edit" size={11} color={theme.amber} strokeWidth={1.6}/>
                  </span>
                )}
              </div>
              <div style={{
                fontFamily: FONTS.sans, fontSize: 12,
                color: theme.muted,
              }}>{p.poet}</div>
            </div>
            <div style={{
              fontFamily: FONTS.sans, fontSize: 12,
              color: theme.faint, marginTop: 2,
            }}>{datesFor[i] || `Feb ${20 - i}`}</div>
          </div>
        ))}

        {/* Free progress / paywall */}
        {!isPaid && savedList.length > 0 && savedList.length < FREE_LIMIT && (
          <div style={{ marginTop: 32 }}>
            <div style={{
              fontFamily: FONTS.sans, fontSize: 11,
              color: theme.muted, marginBottom: 8,
            }}>{FREE_LIMIT - savedList.length} spots left</div>
            <div style={{ height: 3, background: theme.progressTrack, borderRadius: 3, overflow: 'hidden' }}>
              <div style={{
                width: `${(savedList.length / FREE_LIMIT) * 100}%`,
                height: '100%', background: theme.accent,
              }}/>
            </div>
          </div>
        )}

        {overFree && (
          <div style={{
            marginTop: 28,
            background: theme.cardBg, borderRadius: 12,
            padding: '20px 22px', boxShadow: theme.cardShadow,
            textAlign: 'center',
          }}>
            <p style={{
              fontFamily: FONTS.sans, fontSize: 12, lineHeight: 1.5,
              color: theme.muted, marginBottom: 14,
            }}>You've filled your shelf. Upgrade to keep every poem that moves you.</p>
            <button onClick={onUnlock} style={{
              padding: '10px 20px',
              background: 'transparent', color: theme.ink,
              border: `1px solid ${theme.ink}`, borderRadius: 100,
              fontFamily: FONTS.sans, fontSize: 12, fontWeight: 500,
              cursor: 'pointer',
            }}>Unlock unlimited</button>
            <div style={{
              marginTop: 18, height: 2, background: theme.amber, opacity: 0.6,
              borderRadius: 2, width: '60%', marginLeft: 'auto', marginRight: 'auto',
            }}/>
          </div>
        )}
      </div>
    </div>
  );
};

// ─── PROFILE ─────────────────────────────────────────────
const Profile = ({ theme, isPaid, onUnlock, onResetOnboarding, onToggleDark, dark, notesCount = 0,
                   savedCount = 0, notificationTime = '08:00', onNotificationTime,
                   tasteProfile = defaultTasteProfile(), onTasteProfile }) => {
  const [editingTime, setEditingTime] = React.useState(false);
  const updateAxis = (axis, value) => onTasteProfile?.({ ...tasteProfile, [axis]: Number(value) });
  return (
  <div style={{ flex: 1, display: 'flex', flexDirection: 'column', overflow: 'hidden' }}>
    <div style={{ padding: '6px 28px 14px' }}>
      <h1 style={{
        fontFamily: FONTS.serif, fontWeight: 600,
        fontSize: 28, letterSpacing: -0.3, color: theme.ink,
      }}>Profile</h1>
    </div>

    <div style={{ flex: 1, overflowY: 'auto', padding: '4px 28px 100px' }}>
      {/* Streak */}
      <div style={{
        background: theme.cardBg, borderRadius: 12,
        padding: '20px 22px', marginBottom: 24,
        boxShadow: theme.cardShadow,
      }}>
        <div style={{
          fontFamily: FONTS.sans, fontSize: 10, fontWeight: 600,
          letterSpacing: 1.5, color: theme.faint, marginBottom: 8,
        }}>READING</div>
        <div style={{
          fontFamily: FONTS.serif, fontSize: 30, fontWeight: 600,
          color: theme.ink, letterSpacing: -0.4,
        }}>{buildReadingHistory(tasteProfile, isPaid ? 30 : 7).length} poems</div>
        <div style={{
          fontFamily: FONTS.sans, fontSize: 12, color: theme.muted, marginTop: 4,
        }}>{savedCount} kept · {notesCount} notes</div>
      </div>

      {/* Plan */}
      <div style={{
        fontFamily: FONTS.sans, fontSize: 10, fontWeight: 600,
        letterSpacing: 1.5, color: theme.faint, marginBottom: 10,
      }}>PLAN</div>
      <div style={{
        background: theme.cardBg, borderRadius: 12,
        padding: '18px 22px', marginBottom: 24,
        boxShadow: theme.cardShadow,
        display: 'flex', justifyContent: 'space-between', alignItems: 'center',
      }}>
        <div>
          <div style={{
            fontFamily: FONTS.serif, fontSize: 17, fontWeight: 600,
            color: theme.ink, marginBottom: 2,
          }}>{isPaid ? 'Sloem Unlimited' : 'Free'}</div>
          <div style={{ fontFamily: FONTS.sans, fontSize: 12, color: theme.muted }}>
            {isPaid ? 'Full archive · unlimited keeps · unlimited notes' : '7-day archive · 5 keeps · 3 notes'}
          </div>
        </div>
        {!isPaid && (
          <button onClick={onUnlock} style={{
            padding: '8px 16px', background: theme.accent, color: '#fff',
            border: 'none', borderRadius: 100,
            fontFamily: FONTS.sans, fontSize: 12, fontWeight: 500,
            cursor: 'pointer',
          }}>Upgrade</button>
        )}
      </div>

      {/* Settings */}
      <div style={{
        fontFamily: FONTS.sans, fontSize: 10, fontWeight: 600,
        letterSpacing: 1.5, color: theme.faint, marginBottom: 10,
      }}>SETTINGS</div>
      <div style={{
        background: theme.cardBg, borderRadius: 12,
        boxShadow: theme.cardShadow, overflow: 'hidden',
      }}>
        <SettingsRow theme={theme} label="Notifications" detail={`${notificationTime} ›`} onClick={() => setEditingTime(v => !v)}/>
        {editingTime && (
          <div style={{ padding: '0 22px 16px', borderBottom: `1px solid ${theme.border}` }}>
            <input type="time" value={notificationTime} onChange={e => onNotificationTime?.(e.target.value)}
              style={{
                width: '100%', background: theme.surface, color: theme.ink,
                border: `1px solid ${theme.border}`, borderRadius: 8,
                padding: '10px 12px', fontFamily: FONTS.sans, fontSize: 14,
              }}/>
          </div>
        )}
        <SettingsRow theme={theme} label="Night reading" detail={dark ? 'On' : 'Off'} onClick={onToggleDark} toggle/>
        <SettingsRow theme={theme} label="Restart onboarding" detail="›" onClick={onResetOnboarding} last/>
      </div>

      <div style={{
        fontFamily: FONTS.sans, fontSize: 10, fontWeight: 600,
        letterSpacing: 1.5, color: theme.faint, margin: '24px 0 10px',
      }}>TASTE</div>
      <div style={{
        background: theme.cardBg, borderRadius: 12,
        boxShadow: theme.cardShadow, padding: '14px 18px',
      }}>
        {TASTE_AXES.map(axis => (
          <div key={axis.id} style={{ padding: '8px 0' }}>
            <div style={{
              display: 'flex', justifyContent: 'space-between',
              fontFamily: FONTS.sans, fontSize: 11, color: theme.muted,
              marginBottom: 6,
            }}>
              <span>{axis.a}</span>
              <span>{axis.b}</span>
            </div>
            <input type="range" min="-1" max="1" step="0.1" value={tasteProfile[axis.id] || 0}
              onChange={e => updateAxis(axis.id, e.target.value)}
              style={{ width: '100%', accentColor: theme.accent }}/>
          </div>
        ))}
      </div>

      <div style={{
        marginTop: 32, fontFamily: FONTS.sans, fontSize: 11,
        color: theme.faint, textAlign: 'center',
      }}>Sloem · v1.0</div>
    </div>
  </div>
)};

const SettingsRow = ({ theme, label, detail, onClick, last, toggle }) => (
  <div onClick={onClick} style={{
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
    padding: '14px 22px', cursor: onClick ? 'pointer' : 'default',
    borderBottom: last ? 'none' : `1px solid ${theme.border}`,
  }}>
    <span style={{ fontFamily: FONTS.sans, fontSize: 14, color: theme.ink }}>{label}</span>
    <span style={{ fontFamily: FONTS.sans, fontSize: 13, color: theme.muted }}>{detail}</span>
  </div>
);

Object.assign(window, { HomeFeed, Calendar, Kept, Profile });
