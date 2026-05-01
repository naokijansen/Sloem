// Sloem — bottom tab bar
const TabBar = ({ active, onChange, theme }) => {
  const tabs = [
    { id: 'today',    label: 'TODAY',    icon: 'sun' },
    { id: 'calendar', label: 'CALENDAR', icon: 'calendar' },
    { id: 'kept',     label: 'KEPT',     icon: 'bookmark' },
    { id: 'profile',  label: 'PROFILE',  icon: 'profile' },
  ];
  return (
    <div style={{
      position: 'absolute', bottom: 0, left: 0, right: 0,
      paddingBottom: 28, paddingTop: 14,
      display: 'flex', justifyContent: 'space-around',
      background: theme.bg,
      borderTop: `1px solid ${theme.border}`,
      zIndex: 30,
    }}>
      {tabs.map(t => {
        const isActive = active === t.id;
        const color = isActive ? theme.ink : theme.faint;
        return (
          <button key={t.id} onClick={() => onChange(t.id)}
            style={{
              background: 'transparent', border: 'none', cursor: 'pointer',
              display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 5,
              padding: '4px 12px', color,
            }}>
            <Icon name={t.icon} size={20} color={color} strokeWidth={1.4}/>
            <span style={{
              fontFamily: FONTS.sans, fontSize: 10,
              fontWeight: isActive ? 700 : 500,
              letterSpacing: 1.5,
              color,
            }}>{t.label}</span>
          </button>
        );
      })}
    </div>
  );
};

Object.assign(window, { TabBar });
