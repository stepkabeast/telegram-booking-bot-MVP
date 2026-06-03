import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { api } from "../api/client";
import PageHeader from "../components/PageHeader";

const STATUSES = ["", "pending", "confirmed", "cancelled", "completed", "no_show"];
const STATUS_COLORS: Record<string, string> = {
  pending: "bg-amber-100 text-amber-800",
  confirmed: "bg-emerald-100 text-emerald-800",
  cancelled: "bg-rose-100 text-rose-800",
  completed: "bg-sky-100 text-sky-800",
  no_show: "bg-slate-200 text-slate-700",
};

export default function Bookings() {
  const qc = useQueryClient();
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [status, setStatus] = useState("");
  const [selected, setSelected] = useState<any>(null);

  const { data = [] } = useQuery({
    queryKey: ["bookings", dateFrom, dateTo, status],
    queryFn: async () => {
      const params = new URLSearchParams();
      if (dateFrom) params.set("date_from", dateFrom);
      if (dateTo) params.set("date_to", dateTo);
      if (status) params.set("status", status);
      return (await api.get(`/bookings?${params.toString()}`)).data;
    },
  });

  const mut = useMutation({
    mutationFn: async ({ id, status }: { id: number; status: string }) =>
      (await api.put(`/bookings/${id}/status`, { status })).data,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["bookings"] }),
  });

  return (
    <>
      <PageHeader title="Bookings" subtitle="Manage upcoming appointments" />

      <div className="bg-white rounded-xl border border-slate-200 p-4 mb-4 flex flex-wrap gap-3 items-end">
        <div>
          <label className="block text-xs text-slate-500 mb-1">From</label>
          <input
            type="date"
            value={dateFrom}
            onChange={(e) => setDateFrom(e.target.value)}
            className="border border-slate-300 rounded-md px-2 py-1.5 text-sm"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-500 mb-1">To</label>
          <input
            type="date"
            value={dateTo}
            onChange={(e) => setDateTo(e.target.value)}
            className="border border-slate-300 rounded-md px-2 py-1.5 text-sm"
          />
        </div>
        <div>
          <label className="block text-xs text-slate-500 mb-1">Status</label>
          <select
            value={status}
            onChange={(e) => setStatus(e.target.value)}
            className="border border-slate-300 rounded-md px-2 py-1.5 text-sm"
          >
            {STATUSES.map((s) => (
              <option key={s} value={s}>
                {s || "All"}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-left text-slate-500">
            <tr>
              <th className="px-4 py-2.5">Client</th>
              <th>Service</th>
              <th>Staff</th>
              <th>Date</th>
              <th>Time</th>
              <th>Status</th>
              <th>Payment</th>
            </tr>
          </thead>
          <tbody>
            {data.map((b: any) => (
              <tr
                key={b.id}
                onClick={() => setSelected(b)}
                className="border-t border-slate-100 hover:bg-slate-50 cursor-pointer"
              >
                <td className="px-4 py-2">{b.user_full_name || "-"}</td>
                <td>{b.service_name}</td>
                <td>{b.staff_name || "-"}</td>
                <td>{b.date}</td>
                <td>{b.start_time?.slice(0, 5)}</td>
                <td>
                  <span className={`px-2 py-0.5 rounded-full text-xs ${STATUS_COLORS[b.status] || "bg-slate-100"}`}>
                    {b.status}
                  </span>
                </td>
                <td className="text-slate-500">{b.payment_status}</td>
              </tr>
            ))}
            {data.length === 0 && (
              <tr>
                <td colSpan={7} className="px-4 py-6 text-center text-slate-400">
                  No bookings
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {selected && (
        <div
          className="fixed inset-0 bg-black/30 grid place-items-center z-30"
          onClick={() => setSelected(null)}
        >
          <div
            onClick={(e) => e.stopPropagation()}
            className="bg-white rounded-2xl p-6 w-[480px] shadow-2xl"
          >
            <h3 className="text-lg font-semibold mb-2">Booking #{selected.id}</h3>
            <div className="text-sm space-y-1 text-slate-700">
              <div><b>Client:</b> {selected.user_full_name} ({selected.user_phone || "-"})</div>
              <div><b>Service:</b> {selected.service_name}</div>
              <div><b>Staff:</b> {selected.staff_name || "-"}</div>
              <div><b>When:</b> {selected.date} {selected.start_time?.slice(0, 5)}–{selected.end_time?.slice(0, 5)}</div>
              <div><b>Status:</b> {selected.status}</div>
              <div><b>Payment:</b> {selected.payment_status}</div>
              {selected.notes && <div><b>Notes:</b> {selected.notes}</div>}
            </div>
            <div className="mt-5 flex flex-wrap gap-2 justify-end">
              {["confirmed", "completed", "no_show", "cancelled"].map((s) => (
                <button
                  key={s}
                  onClick={() =>
                    mut.mutate({ id: selected.id, status: s }, { onSuccess: () => setSelected(null) })
                  }
                  className="px-3 py-1.5 rounded-md text-sm border border-slate-300 hover:bg-slate-50"
                >
                  Mark {s}
                </button>
              ))}
              <button
                onClick={() => setSelected(null)}
                className="px-3 py-1.5 rounded-md text-sm bg-slate-900 text-white"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
