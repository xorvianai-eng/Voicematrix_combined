import { useCallback, useEffect, useState } from "react";
import { AlertTriangle, CheckCircle2, FileAudio, Loader2, Play, RefreshCw, ShieldCheck } from "lucide-react";
import { toast } from "sonner";
import api, { apiError } from "@/lib/api";
import { Button } from "@/components/ui/button";

const toneFor = (status) => {
  if (["PLAYBACK VERIFIED", "REAL ASSET VERIFIED", "FIXTURE VERIFIED"].includes(status)) return "good";
  if (status === "MAPPING_MISMATCH") return "bad";
  return "pending";
};

function ValidationBadge({ status }) {
  const tone = toneFor(status);
  return <span className={`inline-flex rounded-full border px-2.5 py-1 text-[10px] font-medium tracking-wider ${
    tone === "good" ? "border-primary/30 bg-primary/10 text-primary" :
    tone === "bad" ? "border-red-500/30 bg-red-500/10 text-red-400" :
    "border-amber-500/30 bg-amber-500/10 text-amber-500"
  }`}>{status}</span>;
}

export default function AudioAssetValidationPanel({ programmeId }) {
  const [report, setReport] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [current, reports] = await Promise.all([
        api.get(`/admin/sound-therapy/audio-validation/${programmeId}`),
        api.get("/admin/sound-therapy/audio-validation"),
      ]);
      setReport(current.data);
      setHistory((reports.data.items || []).filter((row) => row.programme_id === programmeId));
    } catch (error) {
      toast.error(apiError(error.response?.data?.detail));
    } finally {
      setLoading(false);
    }
  }, [programmeId]);

  useEffect(() => { load(); }, [load]);

  const run = async () => {
    setBusy(true);
    try {
      const { data } = await api.post(`/admin/sound-therapy/audio-validation/${programmeId}`);
      setReport(data);
      setHistory((rows) => [{
        ...data,
        items: undefined,
      }, ...rows]);
      if (data.overall_status === "PLAYBACK VERIFIED") toast.success("Authorised real assets and exact-file playback verified.");
      else if (data.overall_status === "FIXTURE VERIFIED") toast.warning("Fixture checks passed. Real assets and playback remain unverified.");
      else if (data.overall_status === "MAPPING_MISMATCH") toast.error("Validation mismatches require correction.");
      else toast.warning("Real audio remains NOT YET VALIDATED. Supply authorised Drive access and final mappings.");
    } catch (error) {
      toast.error(apiError(error.response?.data?.detail));
    } finally {
      setBusy(false);
    }
  };

  if (loading) return <div className="py-10 grid place-items-center"><Loader2 className="animate-spin text-primary" /></div>;
  return <section className="rounded-2xl border border-border bg-card overflow-hidden" data-testid="audio-validation-panel">
    <div className="p-5 border-b border-border flex flex-wrap items-start justify-between gap-3">
      <div>
        <h4 className="font-serif text-2xl flex items-center gap-2"><ShieldCheck size={20} className="text-primary" /> Real MP3 validation gate</h4>
        <p className="text-sm text-muted-foreground mt-2 max-w-3xl">Checks actual Drive identity, MP3 metadata, approved mappings, programme/session assignment, integrity, decoded duration, duplicates, pinned versions, and exact-file playback.</p>
      </div>
      <div className="flex gap-2">
        <Button variant="outline" className="rounded-full" onClick={load}><RefreshCw size={14} /> Refresh</Button>
        <Button className="rounded-full" onClick={run} disabled={busy} data-testid="run-audio-validation">
          {busy ? <Loader2 size={14} className="animate-spin" /> : <Play size={14} />} Run validation gate
        </Button>
      </div>
    </div>
    <div className="p-5 space-y-5">
      <div className={`rounded-xl border p-4 flex gap-3 ${report?.overall_status === "PLAYBACK VERIFIED" ? "border-primary/30 bg-primary/5" : "border-amber-500/30 bg-amber-500/5"}`}>
        {report?.overall_status === "PLAYBACK VERIFIED" ? <CheckCircle2 className="text-primary shrink-0" /> : <AlertTriangle className="text-amber-500 shrink-0" />}
        <div className="min-w-0">
          <ValidationBadge status={report?.overall_status || "NOT YET VALIDATED"} />
          <p className="text-sm mt-3">{report?.gate_message}</p>
          <p className="text-xs text-muted-foreground mt-2">Mode: {report?.validation_mode === "fixture" ? "Fixture only" : "Authorised Google Drive"} · Real repository tested: {report?.real_repository_tested ? "Yes" : "No"} · Historical runs for this programme: {history.length}</p>
        </div>
      </div>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <Metric label="Expected MP3s" value={report?.expected_mp3_count || 0} />
        <Metric label="Mismatches" value={report?.mismatch_count || 0} />
        <Metric label="Not validated" value={report?.not_validated_count || 0} />
        <Metric label="Real playback" value={report?.playback_verified ? "Verified" : "Not verified"} />
      </div>
      {report?.items?.length ? <div className="overflow-x-auto rounded-xl border border-border">
        <table className="w-full min-w-[1120px] text-sm" data-testid="audio-validation-table">
          <thead className="bg-secondary text-left text-xs uppercase tracking-wider text-muted-foreground"><tr>{["Expected MP3", "Actual selected MP3", "Planetary / programme mapping", "File status", "Playback status", "Mismatch / evidence"].map((head) => <th className="px-4 py-3 font-medium" key={head}>{head}</th>)}</tr></thead>
          <tbody>{report.items.map((row) => <tr key={row.validation_result_id} className="border-t border-border align-top">
            <td className="px-4 py-4"><p className="font-medium break-words">{row.sequence}. {row.expected_mp3}</p><p className="text-xs text-muted-foreground mt-1">Pinned v{row.pinned_asset_version} · {row.expected_duration_seconds}s expected</p></td>
            <td className="px-4 py-4"><p className="break-words">{row.actual_selected_mp3}</p><p className="text-xs text-muted-foreground mt-1">{row.actual_duration_seconds ? `${row.actual_duration_seconds}s decoded` : "Duration not decoded"}</p></td>
            <td className="px-4 py-4 text-xs"><p>{row.planetary_mapping}</p><p className="text-muted-foreground mt-2">{row.programme_session_mapping}</p></td>
            <td className="px-4 py-4"><ValidationBadge status={row.file_verification_status} /></td>
            <td className="px-4 py-4"><ValidationBadge status={row.playback_verification_status} /></td>
            <td className="px-4 py-4 max-w-sm">{row.mismatches.length ? <ul className="text-xs text-red-400 space-y-1 list-disc pl-4">{row.mismatches.map((message) => <li key={message}>{message}</li>)}</ul> : <div className="text-xs text-muted-foreground space-y-1">{row.notes.map((note) => <p key={note}>{note}</p>)}{!row.notes.length && <p>No mismatch recorded.</p>}</div>}</td>
          </tr>)}</tbody>
        </table>
      </div> : <div className="rounded-xl border border-dashed border-border p-8 text-center text-sm text-muted-foreground"><FileAudio className="mx-auto mb-3" />No programme items have been validated. Running the gate without authorised Drive access will preserve NOT YET VALIDATED.</div>}
    </div>
  </section>;
}

function Metric({ label, value }) {
  return <div className="rounded-xl border border-border bg-secondary/30 p-4"><p className="text-[10px] uppercase tracking-wider text-muted-foreground">{label}</p><p className="font-serif text-xl text-primary mt-1 break-words">{value}</p></div>;
}
