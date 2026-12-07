import { useEffect, useState, useCallback } from "react";
import api, { apiError } from "@/lib/api";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";
import { Loader2, RefreshCw } from "lucide-react";

const today = () => new Date().toISOString().slice(0, 10);

export const AdminScanList = () => {
  const [date, setDate] = useState(today());
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const { data } = await api.get("/public-scans/daily", { params: { date } });
      setData(data);
    } catch (e) {
      toast.error(apiError(e.response?.data?.detail));
    } finally {
      setLoading(false);
    }
  }, [date]);

  useEffect(() => { load(); }, [load]);

  return (
    <div data-testid="admin-scan-list">
      <div className="flex flex-wrap items-end gap-4 mb-6">
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-muted-foreground mb-1.5">Day (UTC)</p>
          <Input type="date" value={date} onChange={(e) => setDate(e.target.value)} className="w-48" data-testid="admin-scan-date" />
        </div>
        <Button variant="outline" className="rounded-full" onClick={load} data-testid="admin-scan-refresh-btn">
          {loading ? <Loader2 className="animate-spin" size={16} /> : <RefreshCw size={16} />} Refresh
        </Button>
        {data && (
          <div className="flex gap-6 ml-auto text-sm">
            <span data-testid="admin-scan-count"><b className="text-foreground text-lg">{data.count}</b> completed scans</span>
            <span data-testid="admin-scan-avg">Avg score <b className="text-primary text-lg">{data.avg_score ?? "—"}</b></span>
          </div>
        )}
      </div>
      <ScanTable items={data?.items || []} />
    </div>
  );
};

const ScanTable = ({ items }) => {
  if (!items.length) return <p className="text-muted-foreground text-sm" data-testid="admin-scan-empty">No completed free scans on this day.</p>;
  return (
    <div className="overflow-x-auto rounded-xl border border-border">
      <table className="w-full text-sm" data-testid="admin-scan-table">
        <thead className="bg-secondary text-left text-xs uppercase tracking-wider text-muted-foreground">
          <tr>{["Time", "Name", "Email", "Age / Gender", "Phone", "Score"].map((h) => <th key={h} className="px-4 py-3 font-medium">{h}</th>)}</tr>
        </thead>
        <tbody>
          {items.map((i) => (
            <tr key={i.scan_id} className="border-t border-border" data-testid={`admin-scan-row-${i.scan_id}`}>
              <td className="px-4 py-3 font-mono text-xs">{i.created_at?.slice(11, 16)}</td>
              <td className="px-4 py-3">{i.name}</td>
              <td className="px-4 py-3">{i.email}</td>
              <td className="px-4 py-3">{i.age} / {i.gender}</td>
              <td className="px-4 py-3">{i.phone || "—"}</td>
              <td className="px-4 py-3 font-semibold text-primary">{i.balance_score}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
