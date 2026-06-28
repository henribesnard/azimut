import { createContext, useContext, useState, useCallback, useRef, useEffect } from 'react';
import { ISSUES } from './data';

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
  });

  const timerRef = useRef(null);

  useEffect(() => {
    timerRef.current = setTimeout(() => {
      setState(s => {
        if (s.screen === 'splash') return { ...s, screen: 'onboarding', history: [...s.history, s.screen] };
        return s;
      });
    }, 2300);
    return () => clearTimeout(timerRef.current);
  }, []);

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
      const done = next >= ISSUES.length;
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
    go,
    back,
    tab,
    answer,
    openVote,
    castFeed,
    toggleFollow,
    setInterpelMode,
  };

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  return useContext(AppContext);
}
