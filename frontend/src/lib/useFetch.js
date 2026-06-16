import { useEffect, useState, useCallback } from 'react';

// Простой загрузчик с состояниями loading/error/data и ручным refetch.
export function useFetch(fn, deps = []) {
  const [state, setState] = useState({ loading: true, data: null, error: null });

  const run = useCallback(() => {
    let live = true;
    setState((s) => ({ ...s, loading: true, error: null }));
    Promise.resolve()
      .then(fn)
      .then((data) => live && setState({ loading: false, data, error: null }))
      .catch((error) => live && setState({ loading: false, data: null, error }));
    return () => { live = false; };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  useEffect(run, [run]);

  return { ...state, refetch: run };
}
