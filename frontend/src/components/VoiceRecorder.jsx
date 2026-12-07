import { useEffect, useRef, useState } from "react";
import WaveformCanvas from "@/components/WaveformCanvas";
import { Button } from "@/components/ui/button";
import { blobToWavBlob } from "@/lib/wavEncoder";
import { Mic, Pause, Play, Square, Trash2, RotateCcw, AlertTriangle, ChevronRight, ShieldAlert, Loader2 } from "lucide-react";
import { toast } from "sonner";

// Recorder engine + UX ported from the VocalMatrix-AI recorder
// (mic permission, 30s timer, live waveform, pause/resume, re-record,
//  min-duration validation, mic cleanup, WebM → mono 16-bit PCM WAV).
// Re-themed to the main site's gold/black palette and adapted to the
// existing `onComplete(blob, filename)` / `busy` contract so /app/scan
// and /app/astro keep working unchanged.

const MAX_SECONDS = 30;
const MIN_SECONDS = 5;

const STATE = {
  IDLE: "idle",
  READY: "ready",
  RECORDING: "recording",
  PAUSED: "paused",
  DONE: "done",
  DENIED: "denied",
  ERROR: "error",
};

function pad(n) { return String(n).padStart(2, "0"); }

export default function VoiceRecorder({ onComplete, busy }) {
  const [state, setState] = useState(STATE.IDLE);
  const [errorMsg, setErrorMsg] = useState("");
  const [elapsedMs, setElapsedMs] = useState(0);
  const [encoding, setEncoding] = useState(false);
  const [micStream, setMicStream] = useState(null);
  const [durationMs, setDurationMs] = useState(0);
  const [previewUrl, setPreviewUrl] = useState(null);

  const streamRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const startedAtRef = useRef(0);
  const accumulatedRef = useRef(0);
  const rafRef = useRef(null);
  const wavRef = useRef(null);
  const previewUrlRef = useRef(null);
  const stateRef = useRef(state);
  useEffect(() => { stateRef.current = state; }, [state]);

  // Cleanup mic + audio + object URLs on unmount
  useEffect(() => () => {
    cancelAnimationFrame(rafRef.current);
    stopStream();
    if (previewUrlRef.current) URL.revokeObjectURL(previewUrlRef.current);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function stopStream() {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((t) => t.stop());
      streamRef.current = null;
      setMicStream(null);
    }
  }

  async function requestMic() {
    setErrorMsg("");
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setState(STATE.ERROR);
      setErrorMsg("Your browser doesn't support microphone capture. Try Chrome, Edge, or Safari.");
      return;
    }
    try {
      const s = await navigator.mediaDevices.getUserMedia({
        audio: { echoCancellation: true, noiseSuppression: false, channelCount: 1, sampleRate: 44100 },
      });
      streamRef.current = s;
      setMicStream(s);
      setState(STATE.READY);
    } catch (e) {
      if (e && (e.name === "NotAllowedError" || e.name === "PermissionDeniedError")) {
        setState(STATE.DENIED);
      } else {
        setState(STATE.ERROR);
        setErrorMsg(e?.message || "Failed to access microphone.");
      }
    }
  }

  function pickMime() {
    const candidates = ["audio/webm;codecs=opus", "audio/webm", "audio/ogg;codecs=opus", "audio/mp4"];
    for (const c of candidates) {
      if (window.MediaRecorder && MediaRecorder.isTypeSupported(c)) return c;
    }
    return "";
  }

  function tick() {
    const now = performance.now();
    const running = stateRef.current === STATE.RECORDING;
    const cur = running ? accumulatedRef.current + (now - startedAtRef.current) : accumulatedRef.current;
    setElapsedMs(Math.min(cur, MAX_SECONDS * 1000));
    if (running && cur >= MAX_SECONDS * 1000) { stopRecording(); return; }
    rafRef.current = requestAnimationFrame(tick);
  }

  function startRecording() {
    if (!streamRef.current) return;
    chunksRef.current = [];
    accumulatedRef.current = 0;
    wavRef.current = null;
    setDurationMs(0);
    setElapsedMs(0);
    if (previewUrlRef.current) { URL.revokeObjectURL(previewUrlRef.current); previewUrlRef.current = null; setPreviewUrl(null); }
    const mime = pickMime();
    const mr = new MediaRecorder(streamRef.current, mime ? { mimeType: mime } : undefined);
    mediaRecorderRef.current = mr;
    mr.ondataavailable = (e) => { if (e.data && e.data.size > 0) chunksRef.current.push(e.data); };
    mr.onstop = onRecorderStop;
    mr.start(200);
    startedAtRef.current = performance.now();
    setState(STATE.RECORDING);
    rafRef.current = requestAnimationFrame(tick);
  }

  function pauseRecording() {
    if (!mediaRecorderRef.current || mediaRecorderRef.current.state !== "recording") return;
    mediaRecorderRef.current.pause();
    accumulatedRef.current += performance.now() - startedAtRef.current;
    setState(STATE.PAUSED);
    cancelAnimationFrame(rafRef.current);
  }

  function resumeRecording() {
    if (!mediaRecorderRef.current || mediaRecorderRef.current.state !== "paused") return;
    mediaRecorderRef.current.resume();
    startedAtRef.current = performance.now();
    setState(STATE.RECORDING);
    rafRef.current = requestAnimationFrame(tick);
  }

  function stopRecording() {
    cancelAnimationFrame(rafRef.current);
    if (!mediaRecorderRef.current || mediaRecorderRef.current.state === "inactive") return;
    if (stateRef.current === STATE.RECORDING) {
      accumulatedRef.current += performance.now() - startedAtRef.current;
    }
    mediaRecorderRef.current.stop();
  }

  async function onRecorderStop() {
    setState((s) => (s === STATE.DENIED || s === STATE.ERROR ? s : STATE.DONE));
    const finalMs = accumulatedRef.current;
    setElapsedMs(finalMs);
    setDurationMs(finalMs);
    setEncoding(true);
    try {
      const mime = mediaRecorderRef.current?.mimeType || "audio/webm";
      const raw = new Blob(chunksRef.current, { type: mime });
      const wav = await blobToWavBlob(raw);
      wavRef.current = wav;
      if (previewUrlRef.current) URL.revokeObjectURL(previewUrlRef.current);
      previewUrlRef.current = URL.createObjectURL(wav);
      setPreviewUrl(previewUrlRef.current);
      toast.success("Recording captured & encoded to WAV");
    } catch (e) {
      console.error("WAV encoding failed", e);
      setState(STATE.ERROR);
      setErrorMsg("Could not encode the recording to WAV. Please try again.");
    } finally {
      setEncoding(false);
    }
  }

  function reRecord() {
    wavRef.current = null;
    if (previewUrlRef.current) { URL.revokeObjectURL(previewUrlRef.current); previewUrlRef.current = null; setPreviewUrl(null); }
    accumulatedRef.current = 0;
    chunksRef.current = [];
    setDurationMs(0);
    setElapsedMs(0);
    setState(streamRef.current ? STATE.READY : STATE.IDLE);
  }

  function proceed() {
    const seconds = durationMs / 1000;
    if (seconds < MIN_SECONDS) {
      toast.error(`Recording is too short (${seconds.toFixed(1)}s). Please record at least ${MIN_SECONDS}s.`);
      return;
    }
    if (!wavRef.current) {
      toast.error("Still encoding — please wait a moment and try again.");
      return;
    }
    stopStream();
    onComplete(wavRef.current, "recording.wav");
  }

  const remainingSec = Math.max(0, MAX_SECONDS - Math.floor(elapsedMs / 1000));
  const progress = Math.min(1, elapsedMs / (MAX_SECONDS * 1000));
  const R = 130;
  const CIRC = 2 * Math.PI * R;
  const active = state === STATE.RECORDING;

  // -------- Permission / error states --------
  if (state === STATE.IDLE) {
    return (
      <div className="rounded-2xl border border-border bg-card p-8 sm:p-12 text-center" data-testid="recorder-idle">
        <div className="mx-auto w-20 h-20 rounded-2xl bg-primary grid place-items-center pulse-ring">
          <Mic className="w-9 h-9 text-primary-foreground" strokeWidth={2.2} />
        </div>
        <h2 className="mt-6 font-serif text-2xl">Grant microphone access</h2>
        <p className="mt-2 text-sm text-muted-foreground max-w-md mx-auto">
          We only listen when you press record. Nothing is captured until you tap the button below.
        </p>
        <Button data-testid="mic-grant-permission-btn" onClick={requestMic} disabled={busy}
          className="mt-6 rounded-full h-12 px-7 bg-primary text-primary-foreground hover:bg-primary/85 font-semibold">
          Enable microphone
        </Button>
      </div>
    );
  }

  if (state === STATE.DENIED) {
    return (
      <div className="rounded-2xl border border-destructive/30 bg-destructive/5 p-8 text-left" data-testid="recorder-denied">
        <div className="flex items-start gap-4">
          <div className="w-12 h-12 rounded-xl bg-destructive/15 border border-destructive/25 grid place-items-center shrink-0">
            <ShieldAlert className="w-6 h-6 text-destructive" />
          </div>
          <div>
            <div className="font-serif text-lg text-foreground">Microphone permission denied</div>
            <p className="mt-1 text-sm text-muted-foreground">
              Allow microphone access in your browser's site settings, then try again.
            </p>
            <ul className="mt-3 text-xs text-muted-foreground list-disc pl-5 space-y-1">
              <li>Click the padlock/mic icon in the URL bar → set Microphone to <em>Allow</em>.</li>
              <li>Ensure no other app is currently using the microphone.</li>
            </ul>
            <Button data-testid="mic-retry-btn" onClick={requestMic}
              className="mt-4 rounded-full h-10 px-5 bg-primary text-primary-foreground hover:bg-primary/85 font-semibold">
              Retry permission
            </Button>
          </div>
        </div>
      </div>
    );
  }

  if (state === STATE.ERROR) {
    return (
      <div className="rounded-2xl border border-destructive/30 bg-destructive/5 p-6 text-left" data-testid="recorder-error">
        <div className="flex items-start gap-3">
          <AlertTriangle className="w-5 h-5 text-destructive mt-0.5" />
          <div>
            <div className="font-serif font-semibold text-foreground">Something went wrong</div>
            <p className="text-sm text-muted-foreground mt-1">{errorMsg}</p>
            <Button onClick={requestMic} variant="outline" className="mt-3 rounded-full border-border">Try again</Button>
          </div>
        </div>
      </div>
    );
  }

  // -------- Active recorder (READY / RECORDING / PAUSED / DONE) --------
  return (
    <div className="rounded-2xl border border-border bg-card p-6 sm:p-8" data-testid="recorder-active">
      <div className="flex flex-col items-center">
        <div className="relative">
          <svg width={300} height={300}>
            <circle cx={150} cy={150} r={R} fill="none" stroke="rgba(212,175,55,0.14)" strokeWidth={8} />
            <circle cx={150} cy={150} r={R} fill="none" stroke="url(#vm-ring-grad)" strokeWidth={8}
              strokeLinecap="round" strokeDasharray={CIRC} strokeDashoffset={CIRC * (1 - progress)}
              style={{ transition: "stroke-dashoffset 0.15s linear" }} transform="rotate(-90 150 150)" />
            <defs>
              <linearGradient id="vm-ring-grad" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stopColor="#E8C766" />
                <stop offset="100%" stopColor="#8A7320" />
              </linearGradient>
            </defs>
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none">
            <div className="font-serif font-extrabold text-6xl text-foreground tabular-nums">
              {pad(Math.floor(elapsedMs / 1000))}
              <span className="text-primary">.</span>
              <span className="text-3xl align-top text-muted-foreground">{pad(Math.floor((elapsedMs % 1000) / 10))}</span>
            </div>
            <div className="text-xs uppercase tracking-[0.25em] text-muted-foreground mt-1">
              {state === STATE.RECORDING && "· REC ·"}
              {state === STATE.PAUSED && "PAUSED"}
              {state === STATE.READY && `READY · ${MAX_SECONDS}s MAX`}
              {state === STATE.DONE && "CAPTURED"}
            </div>
            <div className="mt-1 text-[11px] text-muted-foreground">
              {state === STATE.DONE ? `Duration ${(durationMs / 1000).toFixed(1)}s` : `${remainingSec}s remaining`}
            </div>
          </div>
        </div>

        <div className="mt-6 w-full max-w-xl">
          <WaveformCanvas stream={micStream} active={active} />
        </div>

        <div className="mt-6 flex flex-wrap justify-center gap-3">
          {state === STATE.READY && (
            <Button data-testid="record-start-btn" onClick={startRecording}
              className="rounded-full h-12 px-6 bg-primary text-primary-foreground hover:bg-primary/85 font-semibold">
              <Mic className="w-4 h-4 mr-2" /> Start recording
            </Button>
          )}
          {state === STATE.RECORDING && (
            <>
              <Button data-testid="record-pause-btn" onClick={pauseRecording} variant="outline"
                className="rounded-full h-12 px-5 border-border">
                <Pause className="w-4 h-4 mr-2" /> Pause
              </Button>
              <Button data-testid="record-stop-btn" onClick={stopRecording}
                className="rounded-full h-12 px-5 bg-destructive/90 hover:bg-destructive text-destructive-foreground border-none">
                <Square className="w-4 h-4 mr-2" /> Stop
              </Button>
            </>
          )}
          {state === STATE.PAUSED && (
            <>
              <Button data-testid="record-resume-btn" onClick={resumeRecording}
                className="rounded-full h-12 px-5 bg-primary text-primary-foreground hover:bg-primary/85 font-semibold">
                <Play className="w-4 h-4 mr-2" /> Resume
              </Button>
              <Button data-testid="record-stop-btn" onClick={stopRecording}
                className="rounded-full h-12 px-5 bg-destructive/90 hover:bg-destructive text-destructive-foreground border-none">
                <Square className="w-4 h-4 mr-2" /> Stop
              </Button>
            </>
          )}
          {state === STATE.DONE && (
            <>
              <Button data-testid="record-rerecord-btn" onClick={reRecord} variant="outline"
                className="rounded-full h-12 px-5 border-border" disabled={busy}>
                <RotateCcw className="w-4 h-4 mr-2" /> Re-record
              </Button>
              <Button data-testid="record-delete-btn" onClick={reRecord} variant="outline"
                className="rounded-full h-12 px-5 border-destructive/40 text-destructive hover:bg-destructive/10" disabled={busy}>
                <Trash2 className="w-4 h-4 mr-2" /> Delete
              </Button>
              <Button data-testid="record-continue-btn" onClick={proceed} disabled={encoding || busy}
                className="rounded-full h-12 px-6 bg-primary text-primary-foreground hover:bg-primary/85 font-semibold">
                {busy ? (<><Loader2 className="w-4 h-4 mr-2 animate-spin" /> Analysing…</>)
                  : encoding ? "Encoding WAV…" : (<>Continue <ChevronRight className="w-4 h-4 ml-1" /></>)}
              </Button>
            </>
          )}
        </div>

        {previewUrl && state === STATE.DONE && (
          <div className="mt-6 w-full max-w-xl">
            <div className="text-[10px] uppercase tracking-[0.22em] text-muted-foreground mb-2">Playback</div>
            <audio data-testid="audio-playback-control" src={previewUrl} controls className="w-full" />
            <p className="mt-2 text-[11px] text-muted-foreground">Encoded to mono 16-bit PCM WAV.</p>
          </div>
        )}
      </div>
    </div>
  );
}
