import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../api/client";
import PageHeader from "../components/PageHeader";

type WH = { id?: number; staff_id: number | null; day_of_week: number; start_time: string; end_time: string; is_day_off: boolean };
const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

export default function Settings() {
  const qc = useQueryClient();
  const [businessName, setBusinessName] = useState("");
  const [reminderHours, setReminderHours] = useState(2);

  const { data: defaultWh = [] } = useQuery<WH[]>({
    queryKey: ["wh-default"],
    queryFn: async () => (await api.get("/working-hours")).data,
  });

  const [grid, setGrid] = useState<WH[] | null>(null);
  const rows: WH[] = grid || DAYS.map((_, i) => {
    const existing = defaultWh.find((w) => w.day_of_week === i);
    return existing || { staff_id: null, day_of_week: i, start_time: "09:00", end_time: "18:00", is_day_off: i === 6 };
  });

  const saveWh = useMutation({
    mutationFn: async (items: WH[]) => (await api.put("/working-hours", { items })).data,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["wh-default"] });
      setGrid(null);
    },
  });

  const connectGoogle = async () => {
    const { data } = await api.get("/calendar/auth-url");
    window.open(data.url, "_blank");
  };

  return (
    <>
      <PageHeader title="Settings" subtitle="Business configuration" />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 p-5">
          <h3 className="font-semibold mb-3">Business</h3>
          <label className="block text-sm mb-3">
            <span className="text-slate-500">Business name</span>
            <input value={businessName} onChange={(e) => setBusinessName(e.target.value)}
              className="w-full border border-slate-300 rounded-md px-2 py-1.5" placeholder="My Salon" />
          </label>
          <label className="block text-sm mb-3">
            <span className="text-slate-500">Reminder hours before</span>
            <input type="number" value={reminderHours} onChange={(e) => setReminderHours(Number(e.target.value))}
              className="w-full border border-slate-300 rounded-md px-2 py-1.5" />
          </label>
          <p className="text-xs text-slate-400">
            These values are stored in env vars in the MVP. Wire to a /api/settings endpoint to persist.
          </p>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5">
          <h3 className="font-semibold mb-3">Integrations</h3>
          <button onClick={connectGoogle} className="px-3 py-1.5 rounded-md border border-slate-300 text-sm mr-2">
            Connect Google Calendar
          </button>
          <p className="text-xs text-slate-400 mt-3">
            Payment provider credentials (Payme, Click) live in env vars (see <code>.env.example</code>).
          </p>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-5 mt-4">
        <h3 className="font-semibold mb-3">Default working hours</h3>
        <div className="space-y-2 text-sm">
          {rows.map((row, idx) => (
            <div key={idx} className="grid grid-cols-12 items-center gap-2">
              <div className="col-span-2 text-slate-600">{DAYS[row.day_of_week]}</div>
              <input type="time" disabled={row.is_day_off} value={row.start_time}
                onChange={(e) => { const g = [...rows]; g[idx] = { ...row, start_time: e.target.value }; setGrid(g); }}
                className="col-span-4 border border-slate-300 rounded-md px-2 py-1.5 disabled:bg-slate-100" />
              <input type="time" disabled={row.is_day_off} value={row.end_time}
                onChange={(e) => { const g = [...rows]; g[idx] = { ...row, end_time: e.target.value }; setGrid(g); }}
                className="col-span-4 border border-slate-300 rounded-md px-2 py-1.5 disabled:bg-slate-100" />
              <label className="col-span-2 flex items-center gap-1">
                <input type="checkbox" checked={row.is_day_off}
                  onChange={(e) => { const g = [...rows]; g[idx] = { ...row, is_day_off: e.target.checked }; setGrid(g); }} />
                <span className="text-xs text-slate-500">day off</span>
              </label>
            </div>
          ))}
        </div>
        <div className="mt-4 flex justify-end">
          <button onClick={() => saveWh.mutate(rows)} className="px-3 py-1.5 rounded-md bg-slate-900 text-white text-sm">
            Save hours
          </button>
        </div>
      </div>
    </>
  );
}
