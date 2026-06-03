import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Pencil, Plus, Trash2 } from "lucide-react";
import { api } from "../api/client";
import PageHeader from "../components/PageHeader";

type StaffT = { id?: number; name: string; specialization?: string; is_active: boolean };
type WH = { id?: number; staff_id: number | null; day_of_week: number; start_time: string; end_time: string; is_day_off: boolean };
const DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];

const emptyStaff: StaffT = { name: "", specialization: "", is_active: true };

export default function StaffPage() {
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const [editing, setEditing] = useState<StaffT>(emptyStaff);
  const [whFor, setWhFor] = useState<number | null>(null);

  const { data: staff = [] } = useQuery<StaffT[]>({
    queryKey: ["staff"],
    queryFn: async () => (await api.get("/staff?include_inactive=true")).data,
  });

  const { data: wh = [] } = useQuery<WH[]>({
    queryKey: ["wh", whFor],
    enabled: whFor !== null,
    queryFn: async () => (await api.get(`/working-hours?staff_id=${whFor}`)).data,
  });

  const save = useMutation({
    mutationFn: async (s: StaffT) =>
      s.id ? (await api.put(`/staff/${s.id}`, s)).data : (await api.post("/staff", s)).data,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["staff"] });
      setOpen(false);
    },
  });

  const del = useMutation({
    mutationFn: async (id: number) => api.delete(`/staff/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["staff"] }),
  });

  const [grid, setGrid] = useState<WH[]>([]);
  const ensureGrid = () => {
    if (whFor === null) return [];
    if (grid.length) return grid;
    const next: WH[] = DAYS.map((_, i) => {
      const existing = wh.find((w) => w.day_of_week === i);
      return existing || { staff_id: whFor, day_of_week: i, start_time: "09:00", end_time: "18:00", is_day_off: i === 6 };
    });
    setGrid(next);
    return next;
  };

  const saveWh = useMutation({
    mutationFn: async (items: WH[]) => (await api.put("/working-hours", { items })).data,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["wh", whFor] });
      setWhFor(null);
      setGrid([]);
    },
  });

  return (
    <>
      <PageHeader
        title="Staff"
        subtitle="Specialists and their schedules"
        right={
          <button
            onClick={() => {
              setEditing(emptyStaff);
              setOpen(true);
            }}
            className="px-3 py-1.5 rounded-md bg-slate-900 text-white text-sm flex items-center gap-1.5"
          >
            <Plus size={16} /> Add staff
          </button>
        }
      />

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-left text-slate-500">
            <tr>
              <th className="px-4 py-2.5">Name</th>
              <th>Specialization</th>
              <th>Active</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {staff.map((s) => (
              <tr key={s.id} className="border-t border-slate-100">
                <td className="px-4 py-2 font-medium">{s.name}</td>
                <td>{s.specialization || "-"}</td>
                <td>
                  <span className={`px-2 py-0.5 rounded-full text-xs ${s.is_active ? "bg-emerald-100 text-emerald-800" : "bg-slate-200"}`}>
                    {s.is_active ? "active" : "inactive"}
                  </span>
                </td>
                <td className="text-right pr-3 space-x-1">
                  <button onClick={() => { setWhFor(s.id!); setGrid([]); }} className="px-2 py-1 text-xs border border-slate-300 rounded">
                    Hours
                  </button>
                  <button onClick={() => { setEditing(s); setOpen(true); }} className="p-1.5 hover:bg-slate-100 rounded">
                    <Pencil size={15} />
                  </button>
                  <button onClick={() => s.id && del.mutate(s.id)} className="p-1.5 hover:bg-slate-100 rounded text-rose-600">
                    <Trash2 size={15} />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {open && (
        <div className="fixed inset-0 bg-black/30 grid place-items-center z-30" onClick={() => setOpen(false)}>
          <div onClick={(e) => e.stopPropagation()} className="bg-white rounded-2xl p-6 w-[420px] shadow-2xl">
            <h3 className="text-lg font-semibold mb-4">{editing.id ? "Edit" : "New"} staff</h3>
            <label className="block text-sm mb-3">
              <span className="text-slate-500">Name</span>
              <input className="w-full border border-slate-300 rounded-md px-2 py-1.5" value={editing.name}
                onChange={(e) => setEditing({ ...editing, name: e.target.value })} />
            </label>
            <label className="block text-sm mb-3">
              <span className="text-slate-500">Specialization</span>
              <input className="w-full border border-slate-300 rounded-md px-2 py-1.5" value={editing.specialization || ""}
                onChange={(e) => setEditing({ ...editing, specialization: e.target.value })} />
            </label>
            <label className="flex items-center gap-2 text-sm">
              <input type="checkbox" checked={editing.is_active} onChange={(e) => setEditing({ ...editing, is_active: e.target.checked })} />
              <span>Active</span>
            </label>
            <div className="mt-5 flex justify-end gap-2">
              <button onClick={() => setOpen(false)} className="px-3 py-1.5 rounded-md border border-slate-300 text-sm">Cancel</button>
              <button onClick={() => save.mutate(editing)} className="px-3 py-1.5 rounded-md bg-slate-900 text-white text-sm">Save</button>
            </div>
          </div>
        </div>
      )}

      {whFor !== null && (
        <div className="fixed inset-0 bg-black/30 grid place-items-center z-30" onClick={() => { setWhFor(null); setGrid([]); }}>
          <div onClick={(e) => e.stopPropagation()} className="bg-white rounded-2xl p-6 w-[520px] shadow-2xl">
            <h3 className="text-lg font-semibold mb-4">Working hours</h3>
            <div className="space-y-2 text-sm">
              {ensureGrid().map((row, idx) => (
                <div key={idx} className="grid grid-cols-12 items-center gap-2">
                  <div className="col-span-2 text-slate-600">{DAYS[row.day_of_week]}</div>
                  <input type="time" disabled={row.is_day_off} value={row.start_time}
                    onChange={(e) => { const g = [...grid]; g[idx] = { ...row, start_time: e.target.value }; setGrid(g); }}
                    className="col-span-4 border border-slate-300 rounded-md px-2 py-1.5 disabled:bg-slate-100" />
                  <input type="time" disabled={row.is_day_off} value={row.end_time}
                    onChange={(e) => { const g = [...grid]; g[idx] = { ...row, end_time: e.target.value }; setGrid(g); }}
                    className="col-span-4 border border-slate-300 rounded-md px-2 py-1.5 disabled:bg-slate-100" />
                  <label className="col-span-2 flex items-center gap-1">
                    <input type="checkbox" checked={row.is_day_off}
                      onChange={(e) => { const g = [...grid]; g[idx] = { ...row, is_day_off: e.target.checked }; setGrid(g); }} />
                    <span className="text-xs text-slate-500">off</span>
                  </label>
                </div>
              ))}
            </div>
            <div className="mt-5 flex justify-end gap-2">
              <button onClick={() => { setWhFor(null); setGrid([]); }} className="px-3 py-1.5 rounded-md border border-slate-300 text-sm">Cancel</button>
              <button onClick={() => saveWh.mutate(grid)} className="px-3 py-1.5 rounded-md bg-slate-900 text-white text-sm">Save</button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
