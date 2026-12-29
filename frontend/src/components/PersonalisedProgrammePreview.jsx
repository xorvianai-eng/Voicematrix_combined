import { useCallback, useEffect, useState } from "react";
import api, { apiError } from "@/lib/api";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import SecureAudioPlayer from "@/components/SecureAudioPlayer";
import ProgrammeOutcomePreview from "@/components/ProgrammeOutcomePreview";
import { AlertCircle, Bell, CalendarDays, CheckCircle2, Clock3, FileAudio, Loader2, Settings2, ShieldCheck } from "lucide-react";

const title = (value) => (value || "").replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());
const duration = (seconds) => {
  if (seconds === null || seconds === undefined) return "—";
  const total = Math.round(seconds);
  return `${Math.floor(total / 60)}m ${total % 60}s`;
};
const localDate = () => {
  const now = new Date();
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, "0")}-${String(now.getDate()).padStart(2, "0")}`;
};
const ACTIVE_VIEWS = ["approved", "ready_for_activation", "active", "paused", "completed", "cancelled"];

export default function PersonalisedProgrammePreview() {
  const [items, setItems] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [day, setDay] = useState("all");

  const open = useCallback(async (id) => {
    try {
      const { data } = await api.get(`/sound-therapy/delivery/programmes/${id}`);
      setSelected(data); setDay("all");
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
  }, []);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await api.get("/sound-therapy/delivery/programmes");
      const rows = data.items || [];
      setItems(rows);
      if (rows.length) await open(rows[0].programme_id);
      else setSelected(null);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setLoading(false); }
  }, [open]);
  useEffect(() => { load(); }, [load]);

  const applyListeningEvent = (result) => setSelected((current) => ({
    ...current, progress: result.progress, lifecycle_status: result.lifecycle_status,
    playback_enabled: result.lifecycle_status === "active",
    sessions: current.sessions.map((row) => row.session_id === result.session.session_id ? result.session : row),
    todays_sessions: current.todays_sessions.map((row) => row.session_id === result.session.session_id ? result.session : row),
  }));

  return <div className="border-t border-border p-6 sm:p-8" data-testid="customer-personalised-programme">
    <div className="flex flex-wrap justify-between items-start gap-4 mb-6"><div><p className="text-xs uppercase tracking-[0.18em] text-primary mb-2">My Sound Therapy Programme</p><h3 className="font-serif text-2xl">Your approved programme, listening sessions & progress</h3><p className="text-sm text-muted-foreground mt-2 max-w-2xl">Follow the administrator-approved schedule through private, time-limited playback. External notifications remain disabled.</p></div>{items.length > 1 && <select aria-label="Personalised programme history" value={selected?.programme_id || ""} onChange={(e) => open(e.target.value)} className="h-10 rounded-md border border-border bg-secondary px-3 text-xs">{items.map((item) => <option key={item.programme_id} value={item.programme_id}>{title(item.lifecycle_status)}</option>)}</select>}</div>
    {loading ? <div className="py-10 grid place-items-center"><Loader2 className="animate-spin text-primary" /></div> : !selected ? <div className="rounded-xl border border-dashed border-border p-6 text-center text-sm text-muted-foreground"><Clock3 className="mx-auto mb-3" />Your personalised playlist has not been assembled yet. No audio assets are visible before administrator approval.</div> : !ACTIVE_VIEWS.includes(selected.lifecycle_status) ? <div className="rounded-xl border border-border bg-secondary/30 p-5 flex gap-3"><Clock3 className="text-amber-500 shrink-0 mt-1" /><div><h4 className="font-medium">Your personalised programme is being prepared</h4><p className="text-sm text-muted-foreground mt-2">Unapproved assets, schedules, validation details, and private Drive information remain hidden.</p></div></div> : <><DeliveryExperience data={selected} onUpdate={setSelected} onEvent={applyListeningEvent} /><ApprovedProgramme data={selected} day={day} setDay={setDay} /><ProgrammeOutcomePreview programmeId={selected.programme_id} activityKey={`${selected.progress?.completed_sessions || 0}-${selected.lifecycle_status}`} onSelect={open} /></>}
  </div>;
}

function DeliveryExperience({ data, onUpdate, onEvent }) {
  const [startDate, setStartDate] = useState(localDate());
  const [timezone, setTimezone] = useState(() => Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC");
  const [busy, setBusy] = useState(false);
  const [notifications, setNotifications] = useState([]);
  const [preferences, setPreferences] = useState(null);
  const [showPreferences, setShowPreferences] = useState(false);

  const loadNotifications = useCallback(async () => {
    try {
      const [n, p] = await Promise.all([
        api.get("/sound-therapy/notifications"), api.get("/sound-therapy/notification-preferences"),
      ]);
      setNotifications(n.data.items || []); setPreferences(p.data);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
  }, []);
  useEffect(() => { loadNotifications(); }, [loadNotifications]);

  const activate = async () => {
    setBusy(true);
    try {
      const { data: updated } = await api.post(`/sound-therapy/delivery/programmes/${data.programme_id}/activate`, { start_date: startDate, timezone });
      onUpdate(updated); await loadNotifications();
      toast.success(updated.deduplicated ? "Your active programme was returned without duplicating sessions." : "Programme activated with the approved listening schedule.");
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(false); }
  };
  const markRead = async (id) => {
    try {
      await api.post("/sound-therapy/notifications/read", { notification_id: id });
      setNotifications((rows) => rows.map((row) => row.notification_id === id ? { ...row, read_at: new Date().toISOString() } : row));
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
  };
  const savePreferences = async () => {
    setBusy(true);
    try {
      const { data: saved } = await api.put("/sound-therapy/notification-preferences", preferences);
      setPreferences(saved); toast.success("In-app notification preferences saved. External dispatch remains disabled.");
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(false); }
  };
  const progress = data.progress || {};
  return <section className="mb-7 space-y-5" data-testid="programme-delivery-experience">
    <div className="rounded-2xl border border-border bg-secondary/30 p-5"><div className="flex flex-wrap justify-between gap-3"><div><span className="text-xs uppercase tracking-wider text-primary">{title(data.lifecycle_status)}</span><p className="text-sm text-muted-foreground mt-1">{data.start_date ? `Started ${data.start_date} · ${data.timezone}` : "Select your start date and timezone to activate the approved schedule."}</p></div>{data.lifecycle_status === "active" && <span className="font-serif text-2xl text-primary">Day {progress.current_programme_day}</span>}</div><div className="grid grid-cols-2 md:grid-cols-4 gap-3 mt-4"><ProgressMetric label="Completed" value={progress.completed_sessions || 0} /><ProgressMetric label="Pending" value={progress.pending_sessions || 0} /><ProgressMetric label="Missed" value={progress.missed_sessions || 0} /><ProgressMetric label="Overall progress" value={`${progress.progress_percent || 0}%`} /></div><div className="h-2 rounded-full bg-secondary mt-4 overflow-hidden"><div className="h-full bg-primary transition-all" data-testid="programme-progress-bar" style={{ width: `${progress.progress_percent || 0}%` }} /></div><p className="text-[11px] text-muted-foreground mt-2">Progress is calculated from {progress.total_sessions || 0} scheduled listening sessions, not from the number of tracks or Play clicks.</p></div>
    {data.can_activate && <div className="rounded-xl border border-primary/30 bg-primary/5 p-5 grid sm:grid-cols-2 lg:grid-cols-[1fr_1fr_auto] gap-3 items-end" data-testid="programme-activation-panel"><div><Label htmlFor="programme-start-date">Programme start date</Label><Input id="programme-start-date" type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} className="bg-background mt-1" /></div><div><Label htmlFor="programme-timezone">Your IANA timezone</Label><Input id="programme-timezone" value={timezone} onChange={(e) => setTimezone(e.target.value)} className="bg-background mt-1" /></div><Button className="rounded-full" onClick={activate} disabled={busy || !startDate || !timezone}>{busy ? <Loader2 size={14} className="animate-spin" /> : <CheckCircle2 size={14} />} Activate programme</Button></div>}
    {data.activation_blockers?.length > 0 && <div className="rounded-xl border border-amber-500/30 bg-amber-500/5 p-4 text-sm text-amber-500 flex gap-2"><AlertCircle size={17} className="shrink-0" />{data.activation_blockers.join(" ")} Activation is blocked.</div>}
    {data.lifecycle_status === "paused" && <div className="rounded-xl border border-amber-500/30 p-4 text-sm text-amber-500">Programme access is paused by an administrator. Playback is disabled until it is resumed.</div>}
    {data.lifecycle_status === "cancelled" && <div className="rounded-xl border border-border p-4 text-sm text-muted-foreground">This programme has been cancelled. Existing listening history is preserved.</div>}
    {data.lifecycle_status === "active" && <div><h4 className="font-medium flex items-center gap-2 mb-4"><CalendarDays size={17} className="text-primary" /> Today's scheduled listening sessions</h4><div className="space-y-3">{data.todays_sessions.map((session) => <div key={session.session_id} className="rounded-xl border border-border p-4"><div className="flex flex-wrap justify-between gap-2"><div><p className="text-sm font-medium">{session.sequence}. {session.audio_title}</p><p className="text-xs text-muted-foreground mt-1">{title(session.category)} · {duration(session.duration_seconds)} · {session.listening_period}</p></div><StatusBadge status={session.completion_status} /></div><p className="text-xs text-muted-foreground mt-3">{session.instructions}</p><SecureAudioPlayer programmeId={data.programme_id} session={session} onEvent={onEvent} /></div>)}</div>{!data.todays_sessions.length && <p className="rounded-xl border border-dashed border-border p-5 text-sm text-muted-foreground">No listening sessions are scheduled for today. Your approved full schedule remains below.</p>}</div>}
    <div className="rounded-xl border border-border bg-card p-4"><div className="flex flex-wrap justify-between items-center gap-3"><h4 className="font-medium flex items-center gap-2"><Bell size={16} className="text-primary" /> In-app notifications</h4><Button size="sm" variant="ghost" onClick={() => setShowPreferences(!showPreferences)}><Settings2 size={14} /> Preferences</Button></div><div className="space-y-2 mt-3">{notifications.slice(0, 5).map((notification) => <div key={notification.notification_id} className="rounded-lg border border-border p-3 text-xs flex justify-between gap-3"><div><p className={notification.read_at ? "text-muted-foreground" : "text-primary font-medium"}>{notification.title}</p><p className="text-muted-foreground mt-1">{notification.message}</p></div>{!notification.read_at && <Button size="sm" variant="ghost" onClick={() => markRead(notification.notification_id)}>Mark read</Button>}</div>)}{!notifications.length && <p className="text-xs text-muted-foreground">No in-app notifications yet.</p>}</div>{showPreferences && preferences && <div className="mt-4 border-t border-border pt-4 grid sm:grid-cols-2 gap-3" data-testid="notification-preferences">{[["in_app_enabled", "In-app notifications"], ["daily_reminders", "Daily reminders"], ["missed_sessions", "Missed sessions"], ["milestones", "Programme milestones"], ["completion", "Completion"]].map(([key, label]) => <label key={key} className="text-xs flex items-center gap-2"><input type="checkbox" checked={Boolean(preferences[key])} onChange={(e) => setPreferences({ ...preferences, [key]: e.target.checked })} className="accent-primary" />{label}</label>)}<Button size="sm" className="rounded-full w-fit" onClick={savePreferences} disabled={busy}>Save preferences</Button><p className="text-xs text-muted-foreground sm:col-span-2">Email, SMS, and WhatsApp dispatch are not enabled.</p></div>}</div>
  </section>;
}

function ProgressMetric({ label, value }) {
  return <div className="rounded-lg border border-border bg-background/30 p-3"><p className="text-[10px] uppercase tracking-wider text-muted-foreground">{label}</p><p className="font-serif text-xl text-primary mt-1">{value}</p></div>;
}

function StatusBadge({ status }) {
  return <span className={`inline-flex rounded-full border px-2 py-1 text-[10px] uppercase tracking-wider h-fit ${status === "completed" ? "border-primary/30 text-primary" : status === "missed" ? "border-amber-500/30 text-amber-500" : "border-border text-muted-foreground"}`}>{title(status)}</span>;
}

function ApprovedProgramme({ data, day, setDay }) {
  const days = [...new Set(data.schedule.map((row) => row.day))].sort((a, b) => a - b);
  const schedule = day === "all" ? data.schedule : data.schedule.filter((row) => row.day === Number(day));
  const sessionBySchedule = new Map(data.sessions.map((row) => [row.schedule_id, row]));
  return <div className="space-y-7">
    <div className="rounded-2xl border border-primary/25 bg-primary/5 p-5"><span className="inline-flex rounded-full border border-primary/30 bg-primary/10 px-2.5 py-1 text-[10px] uppercase tracking-wider text-primary">Administrator approved · {title(data.lifecycle_status)}</span><h4 className="font-serif text-3xl text-primary mt-3">{data.programme.name}</h4><p className="text-sm text-muted-foreground mt-1">{data.programme.positioning}</p><div className="grid grid-cols-3 gap-3 mt-5"><Overview label="Programme" value={`${data.programme.duration_days} days`} /><Overview label="Audio tracks" value={data.track_count} /><Overview label="Total audio" value={duration(data.total_audio_seconds)} /></div></div>
    <section><h4 className="font-medium flex items-center gap-2 mb-4"><FileAudio size={17} className="text-primary" /> My personalised audio collection</h4><div className="space-y-3">{data.items.map((item) => <div key={`${item.sequence}-${item.item_id}`} className="rounded-xl border border-border p-4 flex gap-3"><span className="font-serif text-2xl text-primary shrink-0 w-7">{item.sequence}</span><div className="min-w-0 flex-1"><div className="flex flex-wrap justify-between gap-2"><div><p className="text-sm font-medium break-words">{item.audio_title}</p><p className="text-xs text-muted-foreground mt-1">{title(item.category)}{item.planet ? ` · ${title(item.planet)}` : item.session_number ? ` · Session ${item.session_number}` : ""} · {item.file_format.toUpperCase()}</p></div><span className="text-xs text-primary shrink-0">{duration(item.duration_seconds)}</span></div><div className="mt-3 text-xs text-muted-foreground space-y-1">{item.scheduled_listening_periods.map((period) => <p key={period}>{period}</p>)}<p>{item.listening_instructions}</p></div></div></div>)}</div></section>
    <section><div className="flex flex-wrap justify-between items-center gap-3 mb-4"><h4 className="font-medium flex items-center gap-2"><CalendarDays size={17} className="text-primary" /> My day-wise listening schedule</h4><select aria-label="Customer schedule day" value={day} onChange={(e) => setDay(e.target.value)} className="h-9 rounded-md border border-border bg-secondary px-3 text-xs"><option value="all">All days · {data.schedule.length} entries</option>{days.map((value) => <option key={value} value={value}>Day {value}</option>)}</select></div><div className="overflow-x-auto rounded-xl border border-border"><table className="w-full min-w-[720px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr><th className="px-3 py-2">Day</th><th className="px-3 py-2">Track</th><th className="px-3 py-2">Period</th><th className="px-3 py-2">Approved instruction</th><th className="px-3 py-2">Status</th></tr></thead><tbody>{schedule.map((row) => <tr key={row.schedule_id} className="border-t border-border"><td className="px-3 py-3 text-primary">Day {row.day}</td><td className="px-3 py-3">{row.sequence}. {row.audio_title}</td><td className="px-3 py-3">{row.listening_period}</td><td className="px-3 py-3 text-muted-foreground">{row.instructions}</td><td className="px-3 py-3">{sessionBySchedule.has(row.schedule_id) ? <StatusBadge status={sessionBySchedule.get(row.schedule_id).completion_status} /> : <span className="text-xs text-muted-foreground">Not activated</span>}</td></tr>)}</tbody></table></div></section>
    <div className="grid md:grid-cols-2 gap-3"><div className="rounded-xl border border-border bg-secondary/30 p-4 flex gap-3"><ShieldCheck size={18} className="text-primary shrink-0" /><div><p className="text-sm font-medium">Private programme delivery</p><p className="text-xs text-muted-foreground mt-1">No public Drive link, permanent streaming URL, internal mapping, or validation log is provided.</p></div></div><div className="rounded-xl border border-border bg-secondary/30 p-4 flex gap-3"><CheckCircle2 size={18} className="text-primary shrink-0" /><div><p className="text-sm font-medium">My programme progress</p><p className="text-xs text-muted-foreground mt-1">{progressText(data.progress)}</p></div></div></div>
  </div>;
}

function progressText(progress) {
  if (!progress?.total_sessions) return "No listening progress exists before activation. Scheduled sessions will be created from the approved programme.";
  return `${progress.completed_sessions} completed, ${progress.pending_sessions} pending, and ${progress.missed_sessions} missed of ${progress.total_sessions} scheduled sessions. Overall progress ${progress.progress_percent}%.`;
}

function Overview({ label, value }) {
  return <div className="rounded-lg border border-border bg-background/40 p-3 min-w-0"><p className="text-[10px] uppercase tracking-wider text-muted-foreground">{label}</p><p className="font-serif text-lg sm:text-xl mt-1 break-words">{value}</p></div>;
}
