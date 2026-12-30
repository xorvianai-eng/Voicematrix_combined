import { useCallback, useEffect, useState } from "react";
import api, { apiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { toast } from "sonner";
import { AlertTriangle, CheckCircle2, Cloud, Database, FileAudio, FolderSync, HardDrive, Loader2, RefreshCw, ShieldCheck } from "lucide-react";

const BASE = "/admin/sound-therapy/audio";
const date = (value) => value ? new Date(value).toLocaleString() : "—";
const bytes = (value) => value ? `${(Number(value) / 1048576).toFixed(2)} MB` : "0 MB";
const title = (value) => (value || "").replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());

export default function AudioInfrastructureAdmin() {
  const [overview, setOverview] = useState(null);
  const [storage, setStorage] = useState(null);
  const [runs, setRuns] = useState([]);
  const [logs, setLogs] = useState([]);
  const [inventory, setInventory] = useState([]);
  const [links, setLinks] = useState("");
  const [mode, setMode] = useState("incremental");
  const [force, setForce] = useState(false);
  const [busy, setBusy] = useState("");
  const [loading, setLoading] = useState(true);

  const load = useCallback(async (quiet = false) => {
    if (!quiet) setLoading(true);
    const paths = ["ingestion/overview", "ingestion/runs", "ingestion/logs", "storage/status", "storage/inventory"];
    const results = await Promise.allSettled(paths.map((path) => api.get(`${BASE}/${path}`)));
    if (results[0].status === "fulfilled") setOverview(results[0].value.data);
    if (results[1].status === "fulfilled") setRuns(results[1].value.data.items || []);
    if (results[2].status === "fulfilled") setLogs(results[2].value.data.items || []);
    if (results[3].status === "fulfilled") setStorage(results[3].value.data);
    if (results[4].status === "fulfilled") setInventory(results[4].value.data.items || []);
    const failed = results.find((result) => result.status === "rejected");
    if (failed && !quiet) toast.error(apiError(failed.reason?.response?.data?.detail));
    setLoading(false);
  }, []);

  useEffect(() => { load(); }, [load]);

  const health = async () => {
    setBusy("health");
    try {
      const { data } = await api.post(`${BASE}/storage/health`);
      setStorage(data);
      toast.success("Authorised R2 S3 access succeeded. Public bucket policy still needs dashboard review.");
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const ingest = async (selectedMode = mode) => {
    setBusy("ingest");
    try {
      const source_links = selectedMode === "retry_failed" || selectedMode === "reverify" ? [] : links.split(/[\n,]/).map((v) => v.trim()).filter(Boolean);
      const { data } = await api.post(`${BASE}/ingestion`, { source_links, mode: selectedMode, force });
      toast.success(data.message);
      window.setTimeout(() => load(true), 1600);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  return <div className="space-y-6" data-testid="audio-infrastructure-admin">
    <div className="flex flex-wrap items-start justify-between gap-4">
      <div><p className="text-xs uppercase tracking-[0.18em] text-primary">Drive → R2 → Asset Registry</p><h3 className="font-serif text-2xl mt-2">Unified audio ingestion & persistent storage</h3><p className="text-sm text-muted-foreground mt-2 max-w-3xl">Download and decode real audio, calculate SHA-256, prevent duplicates, verify private R2 objects, and expose only verified assets to the existing programme engine. No bucket or public link is created here.</p></div>
      <Button variant="outline" className="rounded-full" onClick={() => load()} disabled={loading}><RefreshCw size={15} className={loading ? "animate-spin" : ""} /> Refresh</Button>
    </div>

    <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
      <Metric label="Links discovered" value={overview?.total_links_discovered} />
      <Metric label="Accessible files" value={overview?.accessible_files} />
      <Metric label="Valid audio" value={overview?.valid_audio_files} />
      <Metric label="R2 verified" value={overview?.successfully_transferred_assets} />
      <Metric label="Failed transfers" value={overview?.failed_transfers} warning />
      <Metric label="Duplicates" value={overview?.duplicates} warning />
      <Metric label="Pending verification" value={overview?.assets_pending_verification} warning />
      <Metric label="Registry storage" value={bytes(overview?.total_storage_bytes)} />
    </div>

    <div className="grid lg:grid-cols-2 gap-5">
      <section className="rounded-2xl border border-border bg-card p-5">
        <div className="flex items-start gap-3"><Cloud className="text-primary shrink-0 mt-1" size={20} /><div><h4 className="font-medium">Cloudflare R2 configuration</h4><p className="text-sm text-muted-foreground mt-2">Credentials: {storage?.credentials_configured ? "Configured" : "Not configured"} · Bucket: {storage?.bucket || "Not configured"}</p></div></div>
        <div className="mt-4 space-y-2 text-xs text-muted-foreground"><p>Existing bucket required: automatic creation is disabled.</p><p>Application public URLs: disabled · Public bucket policy verified: {storage?.bucket_public_access_verified ? "Yes" : "No"}</p><p>Last health check: {storage?.health_check_performed ? "S3 access passed" : "Not performed in this view"}</p></div>
        <Button className="mt-5 rounded-full" variant="outline" onClick={health} disabled={!storage?.ready || busy === "health"} data-testid="r2-health-check">{busy === "health" ? <Loader2 size={14} className="animate-spin" /> : <ShieldCheck size={14} />} Check authorised R2 access</Button>
        {!storage?.ready && <p className="mt-3 text-xs text-amber-500 flex gap-2"><AlertTriangle size={14} /> Backend R2 credentials and an existing bucket are required before ingestion or health checks.</p>}
      </section>

      <section className="rounded-2xl border border-border bg-card p-5">
        <div className="flex items-start gap-3"><FolderSync className="text-primary shrink-0 mt-1" size={20} /><div><h4 className="font-medium">Authorised ingestion</h4><p className="text-sm text-muted-foreground mt-2">Supply Drive file/folder links, or leave empty to use the authorised folders configured in Repository.</p></div></div>
        <Label htmlFor="audio-source-links" className="block mt-4">Google Drive source links</Label>
        <Textarea id="audio-source-links" value={links} onChange={(e) => setLinks(e.target.value)} placeholder="One authorised Drive link per line" className="mt-2 min-h-24 bg-secondary font-mono text-xs" />
        <div className="grid sm:grid-cols-2 gap-3 mt-3 items-end"><div><Label htmlFor="ingestion-mode">Synchronisation mode</Label><select id="ingestion-mode" value={mode} onChange={(e) => setMode(e.target.value)} className="mt-2 h-10 w-full rounded-md border border-border bg-secondary px-3 text-sm"><option value="incremental">Incremental / new links</option><option value="full">Full archive scan</option><option value="retry_failed">Retry failed transfers</option></select></div><label className="flex items-center gap-2 text-xs min-h-10"><input type="checkbox" checked={force} onChange={(e) => setForce(e.target.checked)} className="accent-primary" /> Force re-download and revalidation</label></div>
        <div className="flex flex-wrap gap-2 mt-4"><Button className="rounded-full" onClick={() => ingest()} disabled={!storage?.ready || busy === "ingest"} data-testid="start-audio-ingestion">{busy === "ingest" ? <Loader2 size={14} className="animate-spin" /> : <FileAudio size={14} />} Queue ingestion</Button><Button variant="outline" className="rounded-full" onClick={() => ingest("reverify")} disabled={!storage?.ready || busy === "ingest"}>Re-verify stored objects</Button></div>
        <p className="text-xs text-muted-foreground mt-3">Configuration is not proof of connectivity. Each file receives its own transfer and verification outcome.</p>
      </section>
    </div>

    <section className="rounded-2xl border border-border bg-card overflow-hidden"><div className="p-5 border-b border-border flex items-center gap-2"><Database size={17} className="text-primary" /><h4 className="font-serif text-xl">Ingestion runs</h4></div><RunTable runs={runs} /></section>
    <section className="rounded-2xl border border-border bg-card overflow-hidden"><div className="p-5 border-b border-border flex items-center gap-2"><HardDrive size={17} className="text-primary" /><h4 className="font-serif text-xl">Registry-backed storage inventory</h4><span className="ml-auto text-xs text-muted-foreground">{inventory.length} objects</span></div><InventoryTable rows={inventory} /></section>
    <section className="rounded-2xl border border-border bg-card overflow-hidden"><div className="p-5 border-b border-border"><h4 className="font-serif text-xl">Per-file verification log</h4></div><LogTable rows={logs} /></section>
  </div>;
}

function Metric({ label, value, warning }) {
  return <div className="rounded-xl border border-border bg-card p-4"><p className="text-[10px] uppercase tracking-wider text-muted-foreground">{label}</p><p className={`font-serif text-2xl mt-2 ${warning && Number(value) > 0 ? "text-amber-500" : "text-primary"}`}>{value ?? "—"}</p></div>;
}

function Empty({ children }) { return <p className="p-6 text-sm text-muted-foreground">{children}</p>; }

function RunTable({ runs }) {
  if (!runs.length) return <Empty>No ingestion run has completed. Fixture tests are not shown as real infrastructure evidence.</Empty>;
  return <div className="overflow-x-auto"><table className="w-full min-w-[850px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Started", "Mode", "Status", "Evidence", "Found", "Valid", "Transferred", "Failed", "Duplicates"].map((h) => <th className="px-4 py-3" key={h}>{h}</th>)}</tr></thead><tbody>{runs.map((row) => <tr key={row.run_id} className="border-t border-border"><td className="px-4 py-3">{date(row.started_at)}</td><td className="px-4 py-3">{title(row.mode)}</td><td className="px-4 py-3">{title(row.status)}</td><td className="px-4 py-3">{title(row.evidence_mode)}</td><td className="px-4 py-3">{row.discovered}</td><td className="px-4 py-3">{row.valid_audio}</td><td className="px-4 py-3">{row.transferred}</td><td className="px-4 py-3">{row.failed}</td><td className="px-4 py-3">{row.duplicates}</td></tr>)}</tbody></table></div>;
}

function InventoryTable({ rows }) {
  if (!rows.length) return <Empty>No verified R2 object is registered. Actual cloud inventory is blocked until authorised infrastructure is configured.</Empty>;
  return <div className="overflow-x-auto"><table className="w-full min-w-[980px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Asset ID", "Version", "Object key", "Size", "SHA-256", "Storage state"].map((h) => <th className="px-4 py-3" key={h}>{h}</th>)}</tr></thead><tbody>{rows.map((row) => <tr key={row.asset_id} className="border-t border-border"><td className="px-4 py-3 font-mono text-xs">{row.asset_id}</td><td className="px-4 py-3">v{row.version}</td><td className="px-4 py-3 font-mono text-xs">{row.storage_object_key}</td><td className="px-4 py-3">{bytes(row.file_size_bytes)}</td><td className="px-4 py-3 font-mono text-xs">{row.sha256_checksum?.slice(0, 16)}…</td><td className="px-4 py-3">{title(row.storage_status)}</td></tr>)}</tbody></table></div>;
}

function LogTable({ rows }) {
  if (!rows.length) return <Empty>No per-file ingestion outcomes are available.</Empty>;
  return <div className="overflow-x-auto"><table className="w-full min-w-[900px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Time", "Drive ID", "Asset ID", "Transfer", "Verification", "Evidence", "Error"].map((h) => <th className="px-4 py-3" key={h}>{h}</th>)}</tr></thead><tbody>{rows.map((row) => <tr key={row.ingestion_id} className="border-t border-border"><td className="px-4 py-3">{date(row.ingested_at)}</td><td className="px-4 py-3 font-mono text-xs">{row.source_drive_file_id}</td><td className="px-4 py-3 font-mono text-xs">{row.asset_id || "—"}</td><td className="px-4 py-3">{title(row.transfer_status)}</td><td className="px-4 py-3">{title(row.verification_status)}</td><td className="px-4 py-3">{title(row.evidence_mode)}</td><td className="px-4 py-3 max-w-xs text-xs text-muted-foreground">{row.error || "—"}</td></tr>)}</tbody></table></div>;
}
