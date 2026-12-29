import { useCallback, useEffect, useState } from "react";
import api, { apiError } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Switch } from "@/components/ui/switch";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { toast } from "sonner";
import RecommendationReview from "@/components/admin/RecommendationReview";
import PersonalisedProgrammeStudio from "@/components/admin/PersonalisedProgrammeStudio";
import ProgrammeDeliveryAdmin from "@/components/admin/ProgrammeDeliveryAdmin";
import ProgrammeOutcomesAdmin from "@/components/admin/ProgrammeOutcomesAdmin";
import { AlertTriangle, CheckCircle2, Copy, FileAudio, FolderSync, History, Loader2, Play, Power, RefreshCw, Search, ShieldCheck } from "lucide-react";

const CATEGORIES = {
  planetary_sound: "Planetary Sound Music", core_session: "Core Sound Therapy Sessions",
  beej_mantra: "Beej Mantras", gayatri_mantra: "Gayatri Mantras", diet_plan: "Planetary Diet Plans",
  bach_flower: "Bach Flower Recommendations", aroma_oil: "Aroma Oil Prescriptions",
  crystal: "Crystal Recommendations", rudraksha: "Rudraksha Recommendations",
  nakshatra_deity: "Nakshatra Deity Mantras", guided_instructions: "Guided Instructions",
  other: "Other Approved Assets",
};
const PLANETS = ["sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"];
const PROGRAMMES = ["prarambh", "shakti", "siddhi"];
const NAKSHATRAS = ["ashwini", "bharani", "krittika", "rohini", "mrigashira", "ardra", "punarvasu", "pushya", "ashlesha", "magha", "purva_phalguni", "uttara_phalguni", "hasta", "chitra", "swati", "vishakha", "anuradha", "jyeshtha", "mula", "purva_ashadha", "uttara_ashadha", "shravana", "dhanishta", "shatabhisha", "purva_bhadrapada", "uttara_bhadrapada", "revati"];
const title = (value) => (value || "").replaceAll("_", " ").replace(/\b\w/g, (c) => c.toUpperCase());
const date = (value) => value ? new Date(value).toLocaleString() : "Never";
const emptyMapping = { category: "", planet: "", programme: "", nakshatra: "", session_number: "", approve: false, reason: "Verified administrator mapping" };

function Stat({ label, value, warning }) {
  return <div className="rounded-2xl border border-border bg-card p-5">
    <p className="text-xs uppercase tracking-[0.16em] text-muted-foreground">{label}</p>
    <p className={`font-serif text-3xl mt-2 ${warning ? "text-amber-500" : "text-primary"}`}>{value ?? "—"}</p>
  </div>;
}

function Badge({ children, tone = "muted" }) {
  const styles = tone === "good" ? "border-primary/30 bg-primary/10 text-primary" : tone === "warn" ? "border-amber-500/30 bg-amber-500/10 text-amber-500" : "border-border bg-secondary text-muted-foreground";
  return <span className={`inline-flex rounded-full border px-2.5 py-1 text-[10px] uppercase tracking-wider ${styles}`}>{children}</span>;
}

export default function SoundTherapyAdmin() {
  const [overview, setOverview] = useState(null);
  const [status, setStatus] = useState(null);
  const [assets, setAssets] = useState([]);
  const [syncs, setSyncs] = useState([]);
  const [audits, setAudits] = useState([]);
  const [folders, setFolders] = useState("");
  const [filters, setFilters] = useState({ search: "", category: "", planet: "", programme: "" });
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState("");
  const [selected, setSelected] = useState(null);
  const [mapping, setMapping] = useState(emptyMapping);
  const [preview, setPreview] = useState(null);

  const load = useCallback(async (quiet = false) => {
    if (!quiet) setLoading(true);
    const endpoints = ["overview", "assets", "drive/status", "drive/syncs", "audit-logs"];
    const results = await Promise.allSettled(endpoints.map((path) => api.get(`/admin/sound-therapy/${path}`)));
    if (results[0].status === "fulfilled") setOverview(results[0].value.data);
    if (results[1].status === "fulfilled") setAssets(results[1].value.data.items || []);
    if (results[2].status === "fulfilled") {
      setStatus(results[2].value.data);
      setFolders((current) => current || (results[2].value.data.folder_ids || []).join("\n"));
    }
    if (results[3].status === "fulfilled") setSyncs(results[3].value.data.items || []);
    if (results[4].status === "fulfilled") setAudits(results[4].value.data.items || []);
    const failed = results.find((r) => r.status === "rejected");
    if (failed && !quiet) toast.error(apiError(failed.reason?.response?.data?.detail));
    setLoading(false);
  }, []);

  useEffect(() => { load(); }, [load]);
  useEffect(() => () => { if (preview?.url) URL.revokeObjectURL(preview.url); }, [preview]);

  const search = async (next = filters) => {
    setFilters(next);
    setBusy("search");
    try {
      const params = Object.fromEntries(Object.entries(next).filter(([, value]) => value));
      const { data } = await api.get("/admin/sound-therapy/assets", { params });
      setAssets(data.items || []);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const saveFolders = async () => {
    const folder_ids = [...new Set(folders.split(/[\n,]/).map((v) => v.trim()).filter(Boolean))];
    setBusy("folders");
    try {
      await api.put("/admin/sound-therapy/drive/folders", { folder_ids });
      toast.success("Authorised folder selection saved.");
      await load(true);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const startSync = async () => {
    setBusy("sync");
    try {
      const { data } = await api.post("/admin/sound-therapy/drive/sync");
      toast.success(data.deduplicated ? "A Drive sync is already pending or running." : "Drive sync queued.");
      window.setTimeout(() => load(true), 1400);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const openMapping = (asset) => {
    const current = asset.mappings?.[0];
    setSelected(asset);
    setMapping(current ? { ...emptyMapping, ...current, session_number: current.session_number || "", approve: current.approval_status === "approved" } : emptyMapping);
  };

  const saveMapping = async () => {
    if (!selected || !mapping.category) { toast.error("Select an asset category."); return; }
    setBusy("mapping");
    try {
      const payload = { ...mapping, session_number: mapping.session_number ? Number(mapping.session_number) : null };
      const { data } = await api.post(`/admin/sound-therapy/assets/${selected.asset_id}/mapping`, payload);
      setSelected(null);
      toast.success(data.mapping_status === "approved" ? "Approved mapping saved and audited." : "Mapping saved for review.");
      await load(true);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const updateAsset = async (asset, payload, action) => {
    setBusy(`${action}-${asset.asset_id}`);
    try {
      await api.patch(`/admin/sound-therapy/assets/${asset.asset_id}`, payload);
      toast.success(payload.active ? "Asset activated." : "Asset deactivated.");
      await load(true);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const verify = async (asset) => {
    setBusy(`verify-${asset.asset_id}`);
    try {
      const { data } = await api.post(`/admin/sound-therapy/assets/${asset.asset_id}/verify`);
      toast[data.verification_status === "missing" ? "warning" : "success"](data.verification_status === "missing" ? "File is missing and has been deactivated." : "Drive file verified.");
      await load(true);
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  const play = async (asset) => {
    setBusy(`preview-${asset.asset_id}`);
    try {
      const response = await api.get(`/admin/sound-therapy/assets/${asset.asset_id}/preview`, { responseType: "blob" });
      const url = URL.createObjectURL(response.data);
      setPreview({ url, name: asset.filename });
    } catch (e) { toast.error(apiError(e.response?.data?.detail)); }
    finally { setBusy(""); }
  };

  return <section className="border-t border-border pt-8" data-testid="sound-therapy-admin">
    <div className="flex flex-wrap items-start justify-between gap-4 mb-6">
      <div>
        <p className="text-xs uppercase tracking-[0.2em] text-primary mb-2">Personal Sound Therapy · Phases 2–6</p>
        <h2 className="font-serif text-3xl">Asset Registry, Programme Delivery & Outcomes</h2>
        <p className="text-sm text-muted-foreground mt-2 max-w-3xl">Private assets, deterministic recommendations, approved playlists, secure listening, outcome intelligence, and a separate real-MP3 validation gate. External notifications, payments, public Drive sharing, and JVSCAN changes remain outside scope.</p>
      </div>
      <Button variant="outline" className="rounded-full border-border" onClick={() => load()} disabled={loading}><RefreshCw size={15} className={loading ? "animate-spin" : ""} /> Refresh</Button>
    </div>

    <div className="grid grid-cols-2 md:grid-cols-3 xl:grid-cols-6 gap-3 mb-6">
      <Stat label="Discovered" value={overview?.total_assets} />
      <Stat label="Verified" value={overview?.verified_assets} />
      <Stat label="Unmapped" value={overview?.unmapped_assets} warning={overview?.unmapped_assets > 0} />
      <Stat label="Missing" value={overview?.missing_files} warning={overview?.missing_files > 0} />
      <Stat label="Duplicates" value={overview?.duplicate_assets} warning={overview?.duplicate_assets > 0} />
      <Stat label="Active" value={overview?.active_assets} />
    </div>

    <Tabs defaultValue="repository">
      <TabsList className="bg-secondary rounded-full p-1 flex-wrap h-auto">
        <TabsTrigger value="repository" className="rounded-full">Repository</TabsTrigger>
        <TabsTrigger value="assets" className="rounded-full">Assets & mappings</TabsTrigger>
        <TabsTrigger value="recommendations" className="rounded-full" data-testid="admin-tab-recommendations">Recommendations</TabsTrigger>
        <TabsTrigger value="programme-studio" className="rounded-full" data-testid="admin-tab-programme-studio">Programme Studio</TabsTrigger>
        <TabsTrigger value="delivery" className="rounded-full" data-testid="admin-tab-delivery">Delivery & Listening</TabsTrigger>
        <TabsTrigger value="outcomes" className="rounded-full" data-testid="admin-tab-outcomes">Outcomes & Completion</TabsTrigger>
        <TabsTrigger value="audit" className="rounded-full">Audit history</TabsTrigger>
      </TabsList>

      <TabsContent value="repository" className="pt-6 space-y-6">
        <div className={`rounded-2xl border p-5 flex items-start gap-3 ${status?.ready ? "border-primary/30 bg-primary/5" : "border-amber-500/30 bg-amber-500/5"}`}>
          {status?.ready ? <ShieldCheck className="text-primary shrink-0 mt-0.5" size={20} /> : <AlertTriangle className="text-amber-500 shrink-0 mt-0.5" size={20} />}
          <div className="text-sm">
            <p className="font-medium">{status?.ready ? "Backend configuration present" : "Configuration required before real synchronisation"}</p>
            <p className="text-muted-foreground mt-1">Credentials configured: {status?.credentials_configured ? "Yes" : "No"} · Authorised folders: {status?.folder_count || 0} · Real sync tested: {status?.real_sync_tested ? "Yes" : "No"}</p>
            <p className="text-xs text-muted-foreground mt-2">Service-account keys and OAuth tokens are never accepted or displayed by this React interface.</p>
          </div>
        </div>
        <div className="rounded-2xl border border-border bg-card p-6">
          <Label htmlFor="drive-folders">Administrator-authorised Drive folder IDs</Label>
          <Textarea id="drive-folders" value={folders} onChange={(e) => setFolders(e.target.value)} placeholder="One folder ID per line" className="bg-secondary border-border mt-2 min-h-28 font-mono text-xs" />
          <p className="text-xs text-muted-foreground mt-2">Folders must be shared with the configured least-privilege backend identity. Saving a folder ID does not prove access.</p>
          <div className="flex flex-wrap gap-3 mt-4">
            <Button onClick={saveFolders} disabled={busy === "folders"} className="rounded-full">{busy === "folders" ? <Loader2 className="animate-spin" size={15} /> : null} Save folders</Button>
            <Button variant="outline" onClick={startSync} disabled={!status?.ready || busy === "sync"} className="rounded-full border-border"><FolderSync size={15} className={busy === "sync" ? "animate-spin" : ""} /> Synchronise now</Button>
          </div>
        </div>
        <SyncHistory syncs={syncs} />
      </TabsContent>

      <TabsContent value="assets" className="pt-6">
        <AssetFilters filters={filters} busy={busy} onSearch={search} />
        <AssetTable assets={assets} loading={loading} busy={busy} status={status} onMap={openMapping} onVerify={verify} onPreview={play} onUpdate={updateAsset} />
      </TabsContent>

      <TabsContent value="recommendations" className="pt-6"><RecommendationReview /></TabsContent>
      <TabsContent value="programme-studio" className="pt-6"><PersonalisedProgrammeStudio /></TabsContent>
      <TabsContent value="delivery" className="pt-6"><ProgrammeDeliveryAdmin /></TabsContent>
      <TabsContent value="outcomes" className="pt-6"><ProgrammeOutcomesAdmin /></TabsContent>
      <TabsContent value="audit" className="pt-6"><AuditHistory audits={audits} /></TabsContent>
    </Tabs>

    <MappingDialog selected={selected} mapping={mapping} setMapping={setMapping} busy={busy} onClose={() => setSelected(null)} onSave={saveMapping} />
    <Dialog open={Boolean(preview)} onOpenChange={() => setPreview(null)}>
      <DialogContent className="bg-card border-border">
        <DialogHeader><DialogTitle>Authorised administrator preview</DialogTitle><DialogDescription>{preview?.name}</DialogDescription></DialogHeader>
        {preview?.url && <audio controls autoPlay src={preview.url} className="w-full" data-testid="asset-audio-preview" />}
        <p className="text-xs text-muted-foreground">This private preview is available only to the authenticated administrator. It is not customer audio delivery.</p>
      </DialogContent>
    </Dialog>
  </section>;
}

function AssetFilters({ filters, busy, onSearch }) {
  const update = (key, value) => onSearch({ ...filters, [key]: value });
  return <div className="rounded-2xl border border-border bg-card p-4 mb-4 grid md:grid-cols-2 xl:grid-cols-5 gap-3">
    <div className="relative xl:col-span-2"><Search size={15} className="absolute left-3 top-3.5 text-muted-foreground" /><Input value={filters.search} onChange={(e) => update("search", e.target.value)} placeholder="Search filename" className="bg-secondary border-border pl-9" data-testid="asset-search" /></div>
    <Select value={filters.category} onChange={(v) => update("category", v)} label="All categories" values={CATEGORIES} />
    <Select value={filters.planet} onChange={(v) => update("planet", v)} label="All planets" values={Object.fromEntries(PLANETS.map((v) => [v, title(v)]))} />
    <Select value={filters.programme} onChange={(v) => update("programme", v)} label="All programmes" values={Object.fromEntries(PROGRAMMES.map((v) => [v, title(v)]))} />
    {busy === "search" && <Loader2 size={16} className="animate-spin text-primary" />}
  </div>;
}

function Select({ value, onChange, label, values }) {
  return <select value={value} onChange={(e) => onChange(e.target.value)} className="h-10 w-full min-w-0 rounded-md border border-border bg-secondary px-3 text-sm text-foreground" aria-label={label}>
    <option value="">{label}</option>
    {Object.entries(values).map(([key, text]) => <option value={key} key={key}>{text}</option>)}
  </select>;
}

function AssetTable({ assets, loading, busy, status, onMap, onVerify, onPreview, onUpdate }) {
  if (loading) return <div className="py-16 grid place-items-center"><Loader2 className="animate-spin text-primary" /></div>;
  if (!assets.length) return <div className="rounded-2xl border border-dashed border-border p-12 text-center text-muted-foreground"><FileAudio className="mx-auto mb-4 opacity-60" />No assets match this view. Real assets appear only after an authorised Drive synchronisation or administrator registration.</div>;
  return <div className="overflow-x-auto rounded-2xl border border-border">
    <table className="w-full min-w-[1050px] text-sm" data-testid="asset-registry-table">
      <thead className="bg-secondary text-left text-xs uppercase tracking-wider text-muted-foreground"><tr>{["Asset", "Mapping", "Verification", "Version", "State", "Administrator actions"].map((h) => <th key={h} className="px-4 py-3 font-medium">{h}</th>)}</tr></thead>
      <tbody>{assets.map((asset) => <tr key={asset.asset_id} className="border-t border-border align-top" data-testid={`asset-${asset.asset_id}`}>
        <td className="px-4 py-4 max-w-72"><p className="font-medium break-words">{asset.filename}</p><p className="text-xs text-muted-foreground mt-1">{asset.folder_path || "Folder not supplied"} · {asset.file_extension?.toUpperCase()}</p><p className="text-xs text-muted-foreground mt-1">{asset.file_size_bytes ? `${Math.round(asset.file_size_bytes / 1024)} KB` : "Size unavailable"} · {asset.duration_seconds ? `${asset.duration_seconds}s` : "Duration unavailable"}</p>{asset.is_duplicate && <div className="mt-2"><Badge tone="warn"><Copy size={10} className="mr-1" /> Duplicate</Badge></div>}</td>
        <td className="px-4 py-4"><Badge tone={asset.mapping_status === "approved" ? "good" : "warn"}>{asset.mapping_status || "unmapped"}</Badge><p className="text-xs text-muted-foreground mt-2">{asset.planets?.map(title).join(", ") || "No planet"} · {asset.programmes?.map(title).join(", ") || "No programme"}</p><p className="text-xs text-muted-foreground mt-1">{asset.category_labels?.join(", ") || "No category"}</p></td>
        <td className="px-4 py-4"><Badge tone={asset.verification_status === "verified" ? "good" : "warn"}>{asset.verification_status}</Badge><p className="text-xs text-muted-foreground mt-2">{date(asset.last_verified_at)}</p></td>
        <td className="px-4 py-4">v{asset.version || 1}<p className="text-xs text-muted-foreground mt-1">Synced {date(asset.last_sync_at)}</p></td>
        <td className="px-4 py-4"><Badge tone={asset.production_ready ? "good" : "muted"}>{asset.production_ready ? "Ready" : asset.active ? "Active · incomplete" : "Inactive"}</Badge></td>
        <td className="px-4 py-4"><div className="flex flex-wrap gap-2">
          <Button size="sm" variant="outline" className="rounded-full" onClick={() => onMap(asset)}>Map</Button>
          <Button size="sm" variant="ghost" onClick={() => onVerify(asset)} disabled={!status?.credentials_configured || busy === `verify-${asset.asset_id}`} title={!status?.credentials_configured ? "Backend credentials required" : "Verify availability"}>{busy === `verify-${asset.asset_id}` ? <Loader2 size={13} className="animate-spin" /> : <CheckCircle2 size={13} />} Verify</Button>
          <Button size="sm" variant="ghost" onClick={() => onPreview(asset)} disabled={!status?.ready || asset.verification_status !== "verified" || busy === `preview-${asset.asset_id}`} title={!status?.ready ? "Configured Drive access required" : "Administrator preview"}>{busy === `preview-${asset.asset_id}` ? <Loader2 size={13} className="animate-spin" /> : <Play size={13} />} Preview</Button>
          <Button size="sm" variant="ghost" onClick={() => onUpdate(asset, { active: !asset.active }, "toggle")} disabled={busy === `toggle-${asset.asset_id}`}><Power size={13} />{asset.active ? "Deactivate" : "Activate"}</Button>
        </div></td>
      </tr>)}</tbody>
    </table>
  </div>;
}

function SyncHistory({ syncs }) {
  return <div className="rounded-2xl border border-border bg-card overflow-hidden"><div className="p-5 border-b border-border flex items-center gap-2"><History size={16} className="text-primary" /><h3 className="font-serif text-xl">Synchronisation history</h3></div>
    {!syncs.length ? <p className="p-6 text-sm text-muted-foreground">No synchronisation has run. Configuration alone is not evidence of connectivity.</p> : <div className="overflow-x-auto"><table className="w-full min-w-[720px] text-sm"><thead className="bg-secondary text-left text-xs text-muted-foreground"><tr>{["Started", "Status", "Discovered", "Created", "Updated", "Missing", "Duplicates"].map((h) => <th className="px-4 py-3" key={h}>{h}</th>)}</tr></thead><tbody>{syncs.map((sync) => <tr key={sync.sync_id} className="border-t border-border"><td className="px-4 py-3">{date(sync.started_at)}</td><td className="px-4 py-3"><Badge tone={sync.status === "completed" ? "good" : "warn"}>{sync.status}</Badge></td>{["discovered", "created", "updated", "missing", "duplicates"].map((key) => <td className="px-4 py-3" key={key}>{sync[key] ?? 0}</td>)}</tr>)}</tbody></table></div>}
  </div>;
}

function AuditHistory({ audits }) {
  return <div className="rounded-2xl border border-border bg-card overflow-hidden"><div className="p-5 border-b border-border"><h3 className="font-serif text-xl">Administrator audit history</h3><p className="text-xs text-muted-foreground mt-1">Mapping, activation, verification, registration, and folder changes are recorded with actor and timestamp.</p></div>
    {!audits.length ? <p className="p-6 text-sm text-muted-foreground">No administrator changes recorded yet.</p> : <div className="divide-y divide-border">{audits.map((audit) => <div key={audit.audit_id} className="p-4 flex flex-wrap justify-between gap-3"><div><p className="text-sm font-medium">{title(audit.action)}</p><p className="text-xs text-muted-foreground mt-1">{audit.actor_email} · {audit.entity_type} · {audit.entity_id}</p>{audit.reason && <p className="text-xs text-muted-foreground mt-1">Reason: {audit.reason}</p>}</div><p className="text-xs text-muted-foreground">{date(audit.created_at)}</p></div>)}</div>}
  </div>;
}

function MappingDialog({ selected, mapping, setMapping, busy, onClose, onSave }) {
  const set = (key, value) => setMapping((current) => ({ ...current, [key]: value }));
  const needsPlanet = ["planetary_sound", "beej_mantra", "gayatri_mantra", "diet_plan", "bach_flower", "aroma_oil", "crystal", "rudraksha"].includes(mapping.category);
  const needsNakshatra = mapping.category === "nakshatra_deity";
  const core = mapping.category === "core_session";
  return <Dialog open={Boolean(selected)} onOpenChange={onClose}>
    <DialogContent className="bg-card border-border max-w-2xl max-h-[90vh] overflow-y-auto" data-testid="mapping-editor">
      <DialogHeader><DialogTitle className="font-serif text-2xl">Planetary, programme & session mapping</DialogTitle><DialogDescription>{selected?.filename} · {selected?.verification_status}</DialogDescription></DialogHeader>
      <div className="grid sm:grid-cols-2 gap-4 py-3">
        <div className="sm:col-span-2 space-y-2"><Label>Asset category</Label><Select value={mapping.category} onChange={(v) => set("category", v)} label="Select category" values={CATEGORIES} /></div>
        <div className="space-y-2"><Label>Planet {needsPlanet && "· required"}</Label><Select value={mapping.planet || ""} onChange={(v) => set("planet", v || null)} label="Unassigned" values={Object.fromEntries(PLANETS.map((v) => [v, title(v)]))} /></div>
        <div className="space-y-2"><Label>Programme {core && "· required"}</Label><Select value={mapping.programme || ""} onChange={(v) => set("programme", v || null)} label="Unassigned" values={Object.fromEntries(PROGRAMMES.map((v) => [v, title(v)]))} /></div>
        <div className="space-y-2"><Label>Nakshatra {needsNakshatra && "· required"}</Label><Select value={mapping.nakshatra || ""} onChange={(v) => set("nakshatra", v || null)} label="Unassigned" values={Object.fromEntries(NAKSHATRAS.map((v) => [v, title(v)]))} /></div>
        <div><Label htmlFor="session-number">Core session number {core && "· required"}</Label><Input id="session-number" type="number" min="1" max="100" value={mapping.session_number} onChange={(e) => set("session_number", e.target.value)} className="bg-secondary border-border" placeholder={core ? "Required" : "Optional"} /></div>
        <div className="sm:col-span-2"><Label htmlFor="mapping-reason">Audit reason</Label><Textarea id="mapping-reason" value={mapping.reason} onChange={(e) => set("reason", e.target.value)} className="bg-secondary border-border mt-2" /></div>
        <div className="sm:col-span-2 flex items-center justify-between rounded-xl border border-border p-4"><div><Label htmlFor="mapping-approved">Administrator approved</Label><p className="text-xs text-muted-foreground mt-1">Approval requires a verified Drive file. Incomplete category rules are rejected by the backend.</p></div><Switch id="mapping-approved" checked={mapping.approve} onCheckedChange={(v) => set("approve", v)} disabled={selected?.verification_status !== "verified"} /></div>
      </div>
      <DialogFooter><Button variant="outline" onClick={onClose}>Cancel</Button><Button onClick={onSave} disabled={busy === "mapping"}>{busy === "mapping" && <Loader2 size={14} className="animate-spin" />} Save audited mapping</Button></DialogFooter>
    </DialogContent>
  </Dialog>;
}
