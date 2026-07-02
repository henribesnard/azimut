import { createContext, useContext, useState, useCallback, useRef, useEffect } from 'react';
import { ISSUES as FALLBACK_ISSUES, VOTES as FALLBACK_VOTES, DEPUTY as FALLBACK_DEPUTY, SENATORS as FALLBACK_SENATORS, GROUPS as FALLBACK_GROUPS, THEMES as FALLBACK_THEMES, AGREE as FALLBACK_AGREE, RADAR_DATA as FALLBACK_RADAR } from './data';
import * as api from './api';

const AppContext = createContext();

export function AppProvider({ children }) {
  const [state, setState] = useState({
    screen: 'splash',
    history: [],
    swipe: 0,
    answers: {},
    castVote: null,
    revealVote: 0,
    followed: false,
    interpelMode: 'mail',
    // API data (initialized with fallbacks)
    loading: true,
    error: null,
    votes: FALLBACK_VOTES,
    voteDetails: {},
    deputy: FALLBACK_DEPUTY,
    senators: FALLBACK_SENATORS,
    issues: FALLBACK_ISSUES,
    groups: FALLBACK_GROUPS,
    themes: FALLBACK_THEMES,
    agree: FALLBACK_AGREE,
    radarData: FALLBACK_RADAR,
  });

  const timerRef = useRef(null);

  const loadData = useCallback(async () => {
    try {
      // 1. Discover elus
      const elus = await api.fetchElus();
      const deputeItem = elus.find(e => e.type === 'depute');
      const senateurItems = elus.filter(e => e.type === 'senateur');

      // 2. Fetch deputy detail
      let deputy = FALLBACK_DEPUTY;
      if (deputeItem) {
        deputy = await api.fetchEluDetail(deputeItem.id);
      }

      // 3. Fetch votes list (raw from API for themes building)
      const rawVotes = await api.fetchVotes();

      // 4. Fetch all vote details in parallel
      const detailResults = await Promise.all(
        rawVotes.map(v => api.fetchVoteDetail(v.id))
      );
      const voteDetails = {};
      for (const d of detailResults) {
        voteDetails[d.id] = d;
      }

      // 5. Build votes list with mp positions
      const votes = detailResults.map(d => ({
        id: d.id,
        scrutinId: d.scrutinId,
        theme: d.theme,
        title: d.title,
        outcome: d.outcome,
        mp: '',
      }));

      if (deputeItem) {
        const positions = await Promise.all(
          rawVotes.map(v => api.fetchVoteNominatif(v.id, deputeItem.id).catch(() => 'N/A'))
        );
        for (let i = 0; i < votes.length; i++) {
          votes[i].mp = positions[i];
          voteDetails[votes[i].id].mp = positions[i];
        }
      }

      // 6. Build groups from first vote detail's raw groupes
      let groups = FALLBACK_GROUPS;
      if (rawVotes.length > 0) {
        const firstRaw = await fetch(
          `${import.meta.env.VITE_API_BASE || '/api'}/votes/${rawVotes[0].id}`
        ).then(r => r.json());
        groups = api.buildGroupsFromDetail(firstRaw.groupes);
      }

      // 7. Build themes
      const themes = api.buildThemesFromVotes(rawVotes);

      // 8. Fetch enjeux
      const issues = await api.fetchEnjeux();

      setState(s => ({
        ...s,
        loading: false,
        votes,
        voteDetails,
        deputy,
        senators: senateurItems,
        issues,
        groups,
        themes,
      }));
    } catch (err) {
      console.error('API load failed, using fallback data:', err);
      setState(s => ({ ...s, loading: false, error: err.message }));
    }
  }, []);

  useEffect(() => {
    loadData();
    timerRef.current = setTimeout(() => {
      setState(s => {
        if (s.screen === 'splash') return { ...s, screen: 'onboarding', history: [...s.history, s.screen] };
        return s;
      });
    }, 2300);
    return () => clearTimeout(timerRef.current);
  }, [loadData]);

  const go = useCallback((screen) => {
    setState(s => ({ ...s, history: [...s.history, s.screen], screen }));
  }, []);

  const back = useCallback(() => {
    setState(s => {
      const h = [...s.history];
      const prev = h.pop() || 'home';
      return { ...s, history: h, screen: prev };
    });
  }, []);

  const tab = useCallback((screen) => {
    setState(s => ({ ...s, screen, history: [] }));
  }, []);

  const answer = useCallback((id, val) => {
    setState(s => {
      const answers = { ...s.answers, [id]: val };
      const next = s.swipe + 1;
      const done = next >= s.issues.length;
      return {
        ...s,
        answers,
        swipe: done ? s.swipe : next,
        screen: done ? 'result' : s.screen,
        history: done ? [...s.history, 'swipe'] : s.history,
      };
    });
  }, []);

  const openVote = useCallback((i) => {
    setState(s => ({ ...s, revealVote: i, history: [...s.history, s.screen], screen: 'vote' }));
  }, []);

  const castFeed = useCallback((voteId, position) => {
    setState(s => ({ ...s, castVote: { voteId, position }, history: [...s.history, s.screen], screen: 'ecart' }));
  }, []);

  const toggleFollow = useCallback(() => {
    setState(s => ({ ...s, followed: !s.followed }));
  }, []);

  const setInterpelMode = useCallback((mode) => {
    setState(s => ({ ...s, interpelMode: mode }));
  }, []);

  const value = {
    state,
    go, back, tab, answer, openVote, castFeed, toggleFollow, setInterpelMode,
    // Data
    votes: state.votes,
    voteDetails: state.voteDetails,
    deputy: state.deputy,
    senators: state.senators,
    issues: state.issues,
    groups: state.groups,
    themes: state.themes,
    agree: state.agree,
    radarData: state.radarData,
    loading: state.loading,
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  return useContext(AppContext);
}
