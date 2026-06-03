import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Pencil, Plus, Trash2 } from "lucide-react";
import { api } from "../api/client";
import PageHeader from "../components/PageHeader";

type Service = {
  id?: number;
  name: string;
  description?: string;
  duration_minutes: number;
  price: number;
  currency: string;
  is_active: boolean;
};

const empty: Service = {
  name: "",
  description: "",
  duration_minutes: 30,
  price: 0,
  currency: "UZS",
  is_active: true,
};

export default function Services() {
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const [editing, setEditing] = useState<Service>(empty);

  const { data = [] } = useQuery<Service[]>({
    queryKey: ["services"],
    queryFn: async () => (await api.get("/services?include_inactive=true")).data,
  });

  const save = useMutation({
    mutationFn: async (s: Service) => {
      if (s.id) return (await api.put(`/services/${s.id}`, s)).data;
      return (await api.post("/services", s)).data;
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["services"] });
      setOpen(false);
    },
  });

  const del = useMutation({
    mutationFn: async (id: number) => api.delete(`/services/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["services"] }),
  });

  return (
    <>
      <PageHeader
        title="Services"
        subtitle="What clients can book"
        right={
          <button
            onClick={() => {
              setEditing(empty);
              setOpen(true);
            }}
            className="px-3 py-1.5 rounded-md bg-slate-900 text-white text-sm flex items-center gap-1.5"
          >
            <Plus size={16} /> Add service
          </button>
        }
      />

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-left text-slate-500">
            <tr>
              <th className="px-4 py-2.5">Name</th>
              <th>Duration</th>
              <th>Price</th>
              <th>Active</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {data.map((s) => (
              <tr key={s.id} className="border-t border-slate-100">
                <td className="px-4 py-2 font-medium">{s.name}</td>
                <td>{s.duration_minutes} min</td>
                <td>
                  {Number(s.price).toLocaleString()} {s.currency}
                </td>
                <td>
                  <span className={`px-2 py-0.5 rounded-full text-xs ${s.is_active ? "bg-emerald-100 text-emerald-800" : "bg-slate-200"}`}>
                    {s.is_active ? "active" : "inactive"}
                  </span>
                </td>
                <td className="text-right pr-3">
                  <button
                    onClick={() => {
                      setEditing(s);
                      setOpen(true);
                    }}
                    className="p-1.5 hover:bg-slate-100 rounded"
                  >
                    <Pencil size={15} />
                  </button>
                  <button
                    onClick={() => s.id && del.mutate(s.id)}
                    className="p-1.5 hover:bg-slate-100 rounded text-rose-600"
                  >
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
          <div onClick={(e) => e.stopPropagation()} className="bg-white rounded-2xl p-6 w-[440px] shadow-2xl">
            <h3 className="text-lg font-semibold mb-4">{editing.id ? "Edit" : "New"} service</h3>
            <div className="space-y-3 text-sm">
              <label className="block">
                <span className="text-slate-500">Name</span>
                <input className="w-full border border-slate-300 rounded-md px-2 py-1.5" value={editing.name}
                  onChange={(e) => setEditing({ ...editing, name: e.target.value })} />
              </label>
              <label className="block">
                <span className="text-slate-500">Description</span>
                <textarea className="w-full border border-slate-300 rounded-md px-2 py-1.5" rows={2}
                  value={editing.description || ""} onChange={(e) => setEditing({ ...editing, description: e.target.value })} />
              </label>
              <div className="grid grid-cols-3 gap-3">
                <label className="block">
                  <span className="text-slate-500">Duration (min)</span>
                  <input type="number" className="w-full border border-slate-300 rounded-md px-2 py-1.5"
                    value={editing.duration_minutes}
                    onChange={(e) => setEditing({ ...editing, duration_minutes: Number(e.target.value) })} />
                </label>
                <label className="block">
                  <span className="text-slate-500">Price</span>
                  <input type="number" className="w-full border border-slate-300 rounded-md px-2 py-1.5"
                    value={editing.price}
                    onChange={(e) => setEditing({ ...editing, price: Number(e.target.value) })} />
                </label>
                <label className="block">
                  <span className="text-slate-500">Currency</span>
                  <select className="w-full border border-slate-300 rounded-md px-2 py-1.5"
                    value={editing.currency}
                    onChange={(e) => setEditing({ ...editing, currency: e.target.value })}>
                    <option>UZS</option>
                    <option>USD</option>
                  </select>
                </label>
              </div>
              <label className="flex items-center gap-2">
                <input type="checkbox" checked={editing.is_active}
                  onChange={(e) => setEditing({ ...editing, is_active: e.target.checked })} />
                <span>Active</span>
              </label>
            </div>
            <div className="mt-5 flex justify-end gap-2">
              <button onClick={() => setOpen(false)} className="px-3 py-1.5 rounded-md border border-slate-300 text-sm">Cancel</button>
              <button onClick={() => save.mutate(editing)} className="px-3 py-1.5 rounded-md bg-slate-900 text-white text-sm">Save</button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
