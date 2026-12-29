import { useEffect, useRef, useState } from "react";
import api, { apiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { AlertCircle, Loader2, Pause, Play, RotateCcw } from "lucide-react";

const time = (seconds) => `${Math.floor((seconds || 0) / 60)}:${String(Math.floor((seconds || 0) % 60)).padStart(2, "0")}`;
const eventId = () => globalThis.crypto?.randomUUID?.() || `event-${Date.now()}-${Math.random().toString(16).slice(2)}`;

export default function SecureAudioPlayer({ programmeId, session, onEvent }) {
  const audioRef = useRef(null);
  const lastTick = useRef(0);
  const queue = useRef(Promise.resolve());
  const [loading, setLoading] = useState(false);
  const [playing, setPlaying] = useState(false);
  const [position, setPosition] = useState(session.playback_position_seconds || 0);
  const [error, setError] = useState("");

  const send = (type, at, delta) => {
    const operation = queue.current.then(async () => {
      const { data } = await api.post(`/sound-therapy/delivery/programmes/${programmeId}/listening-events`, {
        session_id: session.session_id, event_id: eventId(), event_type: type,
        position_seconds: Number(at || 0), listened_delta_seconds: Number(delta || 0),
      });
      onEvent(data);
      return data;
    }).catch((e) => {
      setError(apiError(e.response?.data?.detail));
      return null;
    });
    queue.current = operation;
    return operation;
  };

  const elapsed = () => Math.min(60, Math.max(0, (Date.now() - lastTick.current) / 1000));

  const start = async () => {
    setLoading(true); setError("");
    try {
      if (!audioRef.current.src) {
        const { data } = await api.post(`/sound-therapy/delivery/programmes/${programmeId}/playback-grants`, {
          session_id: session.session_id,
        });
        audioRef.current.src = `${process.env.REACT_APP_BACKEND_URL}${data.playback_url}`;
        audioRef.current.currentTime = Math.min(session.playback_position_seconds || 0, session.duration_seconds || 0);
      }
      await audioRef.current.play();
    } catch (e) {
      setError(apiError(e.response?.data?.detail) || "Playback was interrupted. Resume to request new secure access.");
    } finally { setLoading(false); }
  };

  const toggle = () => {
    if (playing) audioRef.current.pause();
    else start();
  };

  useEffect(() => {
    const stopOthers = (event) => {
      if (event.detail !== session.session_id && audioRef.current && !audioRef.current.paused) audioRef.current.pause();
    };
    window.addEventListener("vm-sound-therapy-play", stopOthers);
    return () => window.removeEventListener("vm-sound-therapy-play", stopOthers);
  }, [session.session_id]);

  useEffect(() => {
    setPosition(session.playback_position_seconds || 0);
  }, [session.playback_position_seconds]);

  return <div className="mt-4 rounded-xl border border-border bg-background/40 p-4" data-testid={`secure-player-${session.session_id}`}>
    <audio
      ref={audioRef} preload="none" data-testid={`audio-${session.session_id}`}
      onPlay={() => {
        setPlaying(true); setPosition(audioRef.current.currentTime); lastTick.current = Date.now();
        window.dispatchEvent(new CustomEvent("vm-sound-therapy-play", { detail: session.session_id }));
        send("start", audioRef.current.currentTime, 0);
      }}
      onTimeUpdate={() => {
        const current = audioRef.current.currentTime || 0;
        setPosition(current);
        if (!audioRef.current.paused && Date.now() - lastTick.current >= 5000) {
          const delta = elapsed(); lastTick.current = Date.now();
          send("progress", current, delta);
        }
      }}
      onPause={() => {
        setPlaying(false);
        if (!audioRef.current.ended && audioRef.current.currentTime > 0) {
          const delta = elapsed(); lastTick.current = Date.now();
          send("pause", audioRef.current.currentTime, delta);
        }
      }}
      onEnded={() => {
        setPlaying(false);
        const delta = elapsed(); lastTick.current = Date.now();
        send("complete", audioRef.current.duration || session.duration_seconds, delta);
      }}
      onError={() => {
        setPlaying(false);
        setError("Playback expired or was interrupted. Resume to request new secure access.");
        if (audioRef.current.currentTime > 0) send("interrupted", audioRef.current.currentTime, elapsed());
        audioRef.current.removeAttribute("src");
      }}
    />
    <div className="flex flex-wrap items-center gap-3">
      <Button size="sm" className="rounded-full" onClick={toggle} disabled={loading}>
        {loading ? <Loader2 size={14} className="animate-spin" /> : playing ? <Pause size={14} /> : session.completion_status === "completed" ? <RotateCcw size={14} /> : <Play size={14} />}
        {playing ? "Pause" : session.playback_position_seconds > 0 && session.completion_status !== "completed" ? "Resume" : session.completion_status === "completed" ? "Replay" : "Play securely"}
      </Button>
      <span className="text-xs text-muted-foreground">{time(position)} / {time(session.duration_seconds)}</span>
      <span className="text-xs text-primary">{Math.round(session.actual_listening_seconds || 0)}s listened</span>
    </div>
    <div className="h-1.5 rounded-full bg-secondary mt-3 overflow-hidden"><div className="h-full bg-primary transition-all" style={{ width: `${Math.min(100, (position / session.duration_seconds) * 100 || 0)}%` }} /></div>
    <p className="text-[11px] text-muted-foreground mt-2">Private, time-limited access. Playback position and actual listening are recorded; pressing Play alone never completes a session.</p>
    {error && <p className="text-xs text-amber-500 mt-2 flex items-start gap-1" role="alert"><AlertCircle size={13} className="shrink-0 mt-0.5" />{error}</p>}
  </div>;
}
