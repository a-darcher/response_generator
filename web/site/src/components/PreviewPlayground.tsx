import React, {useEffect, useMemo, useRef, useState} from 'react';

type PreviewResponse = {
  ok: boolean;
  image_base64: string | null;
  trial_activity?: number[][];
  warnings: string[];
};

type Params = {
  n_trials: number;
  seed: number;
  baseline_fr: number;
  response_fr: number;
  latency: number;
  duration: number;
  baseline_T: number;
  stimulus_T: number;
  dt: number;
  induce_refractory_period: boolean;
  kappa: number;
  a: number;
  b: number;
  include_bursts: boolean;
  burst_rate_baseline: number;
  burst_rate_response: number;
  burst_rate_factor: number;
  burst_duration_lam: number;
  burst_alpha: number;
  burst_beta: number;
  burst_multiplier: number;
};

type DefaultsResponse = {
  values: Omit<Params, 'a' | 'b'> & {a: number | null; b: number | null};
  limits: {max_n_trials: number};
};

const API_BASE =
  process.env.NODE_ENV === 'development'
    ? 'http://127.0.0.1:8000'
    : 'https://response-generator.onrender.com';

function NumberInput({
  label,
  value,
  min,
  max,
  step,
  onChange,
}: {
  label: string;
  value: number;
  min?: number;
  max?: number;
  step?: number;
  onChange: (v: number) => void;
}) {
  return (
    <div style={{marginBottom: '1rem'}}>
      <label style={{display: 'block', marginBottom: 8, fontWeight: 600}}>
        {label}
      </label>
      <input
        type="number"
        value={value}
        min={min}
        max={max}
        step={step}
        onChange={(e) => onChange(Number(e.target.value))}
        style={{width: '100%', padding: 6}}
      />
    </div>
  );
}

function Slider({
  label,
  value,
  min,
  max,
  step,
  onChange,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  onChange: (v: number) => void;
}) {
  return (
    <div style={{marginBottom: '1rem'}}>
      <label style={{display: 'block', marginBottom: 8, fontWeight: 600}}>
        {label}: {value}
      </label>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
        style={{width: '100%'}}
      />
    </div>
  );
}

function Checkbox({
  label,
  checked,
  onChange,
}: {
  label: string;
  checked: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <label style={{display: 'block', marginBottom: '1rem'}}>
      <input
        type="checkbox"
        checked={checked}
        onChange={(e) => onChange(e.target.checked)}
        style={{marginRight: 8}}
      />
      {label}
    </label>
  );
}

export default function PreviewPlayground(): JSX.Element {
  const [params, setParams] = useState<Params | null>(null);
  const [maxTrials, setMaxTrials] = useState(500);
  const [defaultsError, setDefaultsError] = useState<string | null>(null);
  const [useBetaShape, setUseBetaShape] = useState(true);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<PreviewResponse | null>(null);

  // Load starting values and limits from the API once, when the page opens
  useEffect(() => {
    const controller = new AbortController();
    fetch(`${API_BASE}/defaults`, {signal: controller.signal})
      .then((res) => {
        if (!res.ok) throw new Error(`Could not load defaults (${res.status})`);
        return res.json();
      })
      .then((d: DefaultsResponse) => {
        setUseBetaShape(d.values.a !== null);
        setParams({...d.values, a: d.values.a ?? 2.0, b: d.values.b ?? 5.0});
        setMaxTrials(d.limits.max_n_trials);
      })
      .catch((err) => {
        if (err.name !== 'AbortError') setDefaultsError(err.message);
      });
    return () => controller.abort();
  }, []);

  function set<K extends keyof Params>(key: K) {
    return (value: Params[K]) =>
      setParams((prev) => (prev ? {...prev, [key]: value} : prev));
  }

  const abortRef = useRef<AbortController | null>(null);

  const payload = useMemo(
    () =>
      params && {
        ...params,
        a: useBetaShape ? params.a : 1.0,
        b: useBetaShape ? params.b : 1.0,
      },
    [params, useBetaShape]
  );

  // Request a new preview whenever the inputs change (debounced by 250 ms)
  useEffect(() => {
    if (!payload) return; // defaults not loaded yet

    const timeoutId = window.setTimeout(async () => {
      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      setLoading(true);
      setError(null);

      try {
        const res = await fetch(`${API_BASE}/preview`, {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(payload),
          signal: controller.signal,
        });

        if (!res.ok) {
          const text = await res.text();
          throw new Error(text || `Request failed with ${res.status}`);
        }

        const data: PreviewResponse = await res.json();
        setResult(data);
      } catch (err) {
        if (err instanceof DOMException && err.name === 'AbortError') {
          return;
        }
        setError(err instanceof Error ? err.message : 'Unknown error');
      } finally {
        setLoading(false);
      }
    }, 250);

    return () => {
      window.clearTimeout(timeoutId);
    };
  }, [payload]);

  const downloadTrialActivityCsv = () => {
    if (!result?.trial_activity) return;

    const rows = result.trial_activity.flatMap((trial, trialIndex) =>
      trial.map((spikeTime) => `${trialIndex},${spikeTime}`)
    );

    const csv = ['trial,spike_time', ...rows].join('\n');

    const blob = new Blob([csv], {type: 'text/csv'});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');

    a.href = url;
    a.download = `trial_activity_seed_${params?.seed}_n_${params?.n_trials}.csv`;
    document.body.appendChild(a);
    a.click();

    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  if (!params) {
    return (
      <p>
        {defaultsError ??
          'Starting the generator… this can take ~50 seconds on the first visit.'}
      </p>
    );
  }

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: '380px 1fr',
        gap: '2rem',
        alignItems: 'start',
        height: '90vh',
        overflow: 'hidden',
      }}
    >
      <section
        style={{
          border: '1px solid #ddd',
          borderRadius: 12,
          padding: '1rem',
          maxHeight: '90vh',
          overflowY: 'auto',
          position: 'sticky',
          top: '1rem',
        }}
      >
        <h2>Inputs</h2>

        <NumberInput
          label="Number of trials"
          value={params.n_trials}
          min={1}
          max={maxTrials}
          step={1}
          onChange={set('n_trials')}
        />

        <Slider
          label="Baseline firing rate (Hz)"
          value={params.baseline_fr}
          min={0.01}
          max={50}
          step={0.5}
          onChange={set('baseline_fr')}
        />

        <Slider
          label="Response firing rate (Hz)"
          value={params.response_fr}
          min={0.01}
          max={100}
          step={0.5}
          onChange={set('response_fr')}
        />

        <Slider
          label="Latency (s)"
          value={params.latency}
          min={0}
          max={1}
          step={0.01}
          onChange={set('latency')}
        />

        <Slider
          label="Duration (s)"
          value={params.duration}
          min={0.01}
          max={2}
          step={0.01}
          onChange={set('duration')}
        />

        <Slider
          label="Baseline window T (s)"
          value={params.baseline_T}
          min={0.1}
          max={5}
          step={0.1}
          onChange={set('baseline_T')}
        />

        <Slider
          label="Stimulus window T (s)"
          value={params.stimulus_T}
          min={0.1}
          max={5}
          step={0.1}
          onChange={set('stimulus_T')}
        />

        {/* <Slider
          label="dt (s)"
          value={params.dt}
          min={0.0005}
          max={0.02}
          step={0.0005}
          onChange={set('dt')}
        /> */}

        <NumberInput
          label="Seed"
          value={params.seed}
          min={0}
          max={100000000}
          step={1}
          onChange={set('seed')}
        />

        <Checkbox
          label="Induce refractory period"
          checked={params.induce_refractory_period}
          onChange={set('induce_refractory_period')}
        />

        <Checkbox
          label="Use beta-shaped response"
          checked={useBetaShape}
          onChange={setUseBetaShape}
        />

        {useBetaShape && (
          <>
            <Slider
              label="Beta alpha (a)"
              value={params.a}
              min={1}
              max={20}
              step={0.1}
              onChange={set('a')}
            />
            <Slider
              label="Beta beta (b)"
              value={params.b}
              min={1}
              max={20}
              step={0.1}
              onChange={set('b')}
            />
          </>
        )}

        <Checkbox
          label="Include bursts"
          checked={params.include_bursts}
          onChange={set('include_bursts')}
        />

        {params.include_bursts && (
          <>

          <p style={{fontStyle: 'italic', fontSize: '0.7rem', color: '#555'}}>
          High burst rates can increase generation time. 
          </p>

            <Slider
              label="Burst rate baseline (Hz)"
              value={params.burst_rate_baseline}
              min={0.01}
              max={20}
              step={0.1}
              onChange={set('burst_rate_baseline')}
            />
            <Slider
              label="Burst rate response (Hz)"
              value={params.burst_rate_response}
              min={0.01}
              max={20}
              step={0.1}
              onChange={set('burst_rate_response')}
            />
            <Slider
              label="Burst rate factor"
              value={params.burst_rate_factor}
              min={0.1}
              max={10}
              step={0.1}
              onChange={set('burst_rate_factor')}
            />
            <Slider
              label="Burst duration λ (ms)"
              value={params.burst_duration_lam}
              min={1}
              max={300}
              step={1}
              onChange={set('burst_duration_lam')}
            />
            <Slider
              label="Burst alpha"
              value={params.burst_alpha}
              min={1}
              max={10}
              step={0.1}
              onChange={set('burst_alpha')}
            />
            <Slider
              label="Burst beta"
              value={params.burst_beta}
              min={1}
              max={10}
              step={0.1}
              onChange={set('burst_beta')}
            />
            <Slider
              label="Burst multiplier"
              value={params.burst_multiplier}
              min={1}
              max={50}
              step={0.1}
              onChange={set('burst_multiplier')}
            />
          </>
        )}

        <h3 style={{marginTop: '1rem'}}>Function Input</h3>
        <pre style={{fontSize: 12, overflowX: 'auto'}}>
          {JSON.stringify(payload, null, 2)}
        </pre>
      </section>

      <section
        style={{
          border: '1px solid #ddd',
          borderRadius: 12,
          padding: '1rem',
          maxHeight: '90vh',
          overflowY: 'auto',
          position: 'sticky',
          top: '1rem',
        }}
      >
        <h2>Generated Response</h2>
        <p style={{fontStyle: 'italic', fontSize: '0.9rem', color: '#555'}}>
          It can take ~50 seconds to initiate the generator.
        </p>
        {loading && <p>updating…</p>}

        {error && (
          <div style={{padding: '1rem', border: '1px solid #c33'}}>
            {error}
          </div>
        )}

        {!error && !result && !loading && <p>Adjust sliders to see output.</p>}

        {result && (
          <>
            {result.image_base64 ? (
              <img
                src={`data:image/png;base64,${result.image_base64}`}
                alt="Preview"
                style={{maxWidth: '100%', borderRadius: 8}}
              />
            ) : (
              <p>No image returned.</p>
            )}

            {result.trial_activity && (
              <div style={{display: 'flex', justifyContent: 'center', marginTop: '1rem'}}>
              <button
                type="button"
                onClick={downloadTrialActivityCsv}
                style={{
                  marginTop: '1rem',
                  padding: '0.5rem 0.75rem',
                  border: '1px solid #888',
                  borderRadius: 8,
                  background: 'white',
                  cursor: 'pointer',
                }}
              >
                Download response activity (CSV)
              </button>
              </div>
            )}

            {result.warnings.length > 0 && (
              <>
                <h3>Warnings</h3>
                <ul>
                  {result.warnings.map((warning, i) => (
                    <li key={i}>{warning}</li>
                  ))}
                </ul>
              </>
            )}
          </>
        )}
      </section>
    </div>
  );
}