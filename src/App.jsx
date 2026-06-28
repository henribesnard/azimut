import { AppProvider, useApp } from './context';
import { C } from './data';
import {
  Splash, Onboarding, Swipe, Result, Localisation,
  Home, Vote, Ecart, Elu, MesElus, Explorer, MonAzimut,
  Interpeller, Notification, Reglages, Confidentialite, DarkPreview,
} from './screens';
import './App.css';

const SCREENS = {
  splash: Splash,
  onboarding: Onboarding,
  swipe: Swipe,
  result: Result,
  localisation: Localisation,
  home: Home,
  vote: Vote,
  ecart: Ecart,
  elu: Elu,
  mesElus: MesElus,
  explorer: Explorer,
  monAzimut: MonAzimut,
  interpeller: Interpeller,
  notification: Notification,
  reglages: Reglages,
  confidentialite: Confidentialite,
  darkpreview: DarkPreview,
};

const TAB_DEFS = [
  { key: 'home', label: 'Accueil', icon: '◉' },
  { key: 'mesElus', label: 'Mes élus', icon: '⚑' },
  { key: 'explorer', label: 'Explorer', icon: '◈' },
  { key: 'monAzimut', label: 'Mon Azimut', icon: '✵' },
];

function PhoneShell() {
  const { state, tab } = useApp();
  const screen = state.screen;
  const dark = screen === 'darkpreview';
  const tabsOn = ['home', 'mesElus', 'explorer', 'monAzimut'].includes(screen);

  const ScreenComponent = SCREENS[screen] || Home;
  const statusColor = dark ? '#f3f1ea' : '#1c2826';
  const homeBarColor = dark ? 'rgba(243,241,234,.85)' : '#1c2826';
  const screenWrapStyle = { position: 'relative', minHeight: '100%', background: dark ? '#0f1816' : 'transparent' };

  return (
    <div style={{ minHeight: '100vh', width: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'radial-gradient(120% 120% at 50% 0%, #eef1ee 0%, #e3e7e4 60%, #d9ddda 100%)', fontFamily: "'Hanken Grotesk',system-ui,sans-serif", padding: '32px 16px' }}>
      <div style={{ position: 'relative', width: 390, height: 844, background: '#FBFAF7', borderRadius: 46, boxShadow: '0 2px 4px rgba(20,40,38,.12),0 28px 70px -12px rgba(20,40,38,.35),0 0 0 11px #1c2826,0 0 0 12px #0c1413', overflow: 'hidden', display: 'flex', flexDirection: 'column' }}>

        {/* Status bar */}
        <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: 54, zIndex: 60, display: 'flex', alignItems: 'flex-end', justifyContent: 'space-between', padding: '0 30px 8px', pointerEvents: 'none', color: statusColor, fontWeight: 600, fontSize: 15 }}>
          <span style={{ letterSpacing: '.3px' }}>9:41</span>
          <span style={{ display: 'flex', gap: 7, alignItems: 'center' }}>
            <svg width="18" height="12" viewBox="0 0 18 12" fill="none"><rect x="0" y="7" width="3" height="5" rx="1" fill="currentColor"/><rect x="5" y="4" width="3" height="8" rx="1" fill="currentColor"/><rect x="10" y="1.5" width="3" height="10.5" rx="1" fill="currentColor"/><rect x="15" y="0" width="3" height="12" rx="1" fill="currentColor" opacity=".4"/></svg>
            <svg width="17" height="12" viewBox="0 0 17 12" fill="none"><path d="M8.5 2.4c2.3 0 4.4.9 6 2.4l1.2-1.3A11 11 0 0 0 8.5.6 11 11 0 0 0 1.3 3.5L2.5 4.8a8.6 8.6 0 0 1 6-2.4Z" fill="currentColor"/><path d="M8.5 6c1.2 0 2.3.5 3.1 1.3l1.2-1.3a6.6 6.6 0 0 0-8.6 0l1.2 1.3A4.4 4.4 0 0 1 8.5 6Z" fill="currentColor"/><circle cx="8.5" cy="10" r="1.7" fill="currentColor"/></svg>
            <svg width="26" height="13" viewBox="0 0 26 13" fill="none"><rect x="1" y="1" width="21" height="11" rx="3" stroke="currentColor" strokeOpacity=".5" fill="none"/><rect x="3" y="3" width="16" height="7" rx="1.5" fill="currentColor"/><rect x="23.5" y="4.5" width="1.5" height="4" rx=".75" fill="currentColor" opacity=".5"/></svg>
          </span>
        </div>

        {/* Screen viewport */}
        <div style={{ position: 'relative', flex: '1 1 0', minHeight: 0, overflowY: 'auto', overflowX: 'hidden' }}>
          <div key={screen} style={screenWrapStyle}>
            <ScreenComponent />
          </div>
        </div>

        {/* Bottom tab bar */}
        {tabsOn && (
          <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, zIndex: 50, height: 86, background: 'rgba(251,250,247,.86)', backdropFilter: 'blur(18px)', borderTop: '1px solid #e7e5dd', display: 'flex', alignItems: 'flex-start', justifyContent: 'space-around', padding: '11px 12px 0' }}>
            {TAB_DEFS.map(t => {
              const active = screen === t.key;
              return (
                <button key={t.key} onClick={() => tab(t.key)} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 3, background: 'none', border: 'none', cursor: 'pointer', padding: '2px 6px', color: active ? C.teal : '#9aa39c', fontFamily: 'Hanken Grotesk', flex: 1 }}>
                  <span style={{ fontSize: 21, lineHeight: 1, fontWeight: active ? 700 : 400 }}>{t.icon}</span>
                  <span style={{ fontSize: 10.5, fontWeight: 600, letterSpacing: '.1px' }}>{t.label}</span>
                </button>
              );
            })}
          </div>
        )}

        {/* Home indicator */}
        <div style={{ position: 'absolute', bottom: 8, left: '50%', transform: 'translateX(-50%)', width: 128, height: 5, borderRadius: 3, background: homeBarColor, zIndex: 70, pointerEvents: 'none' }} />
      </div>
    </div>
  );
}

function App() {
  return (
    <AppProvider>
      <PhoneShell />
    </AppProvider>
  );
}

export default App;
