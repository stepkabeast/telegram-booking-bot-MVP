import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "../api/client";
import PageHeader from "../components/PageHeader";

const HOURS = Array.from({ length: 13 }, (_, i) => 8 + i); // 08..20

const STATUS_BG: Record<string, string> = {
  confirmed: "bg-emerald-200 border-emerald-400 text-emerald-900",
  pending: "bg-amber-100 border-amber-300 text-amber-900",
  cancelled: "bg-rose-100 border-rose-300 text-rose-900 line-through",
  completed: "bg-sky-100 border-sky-300 text-sky-900",
  no_show: "bg-slate-200 border-slate-300 text-slate-700",
};

function startOfWeek(d: Date) {
  const x = new Date(d);
  const day = (x.getDay() + 6) % 7; // Mon=0
  x.setDate(x.getDate() - day);
  x.setHours(0, 0, 0, 0);
  return x;
}

export default function Calendar() {
  const [weekStart, setWeekStart] = useState(() => startOfWeek(new Date()));
  const days = useMemo(
    () =>
      Array.from({ length: 7 }, (_, i) => {
        const d = new Date(weekStart);
        d.setDate(d.getDate() + i);
        return d;
      }),
    [weekStart]
  );

  const from = days[0].toISOString().slice(0, 10);
  const to = days[6].toISOString().slice(0, 10);

  const { data = [] } = useQuery({
    queryKey: ["calendar", from, to],
    queryFn: async () => (await api.get(`/bookings?date_from=${from}&date_to=${to}&limit=200`)).data,
  });

  return (
    <>
      <PageHeader
        title="Calendar"
        subtitle={`${from} → ${to}`}
        right={
          <div className="flex gap-2">
            <button
              onClick={() => {
                const d = new Date(weekStart);
                d.setDate(d.getDate() - 7);
                setWeekStart(d);
              }}
              className="px-3 py-1.5 rounded-md border border-slate-300 text-sm"
            >
              ←
            </button>
            <button
              onClick={() => setWeekStart(startOfWeek(new Date()))}
              className="px-3 py-1.5 rounded-md border border-slate-300 text-sm"
            >
              Today
            </button>
            <button
              onClick={() => {
                const d = new Date(weekStart);
                d.setDate(d.getDate() + 7);
                setWeekStart(d);
              }}
              className="px-3 py-1.5 rounded-md border border-slate-300 text-sm"
            >
              →
            </button>
          </div>
        }
      />
      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <div className="grid grid-cols-8 text-xs bg-slate-50 border-b border-slate-200">
          <div className="px-2 py-2 text-slate-500">Time</div>
          {days.map((d) => (
            <div key={d.toISOString()} className="px-2 py-2 text-slate-700 font-medium">
              {d.toLocaleDateString(undefined, { weekday: "short", day: "2-digit", month: "2-digit" })}
            </div>
          ))}
        </div>
        <div className="grid grid-cols-8">
          <div className="border-r border-slate-200">
            {HOURS.map((h) => (
              <div key={h} className="h-14 text-xs text-slate-500 px-2 pt-1 border-b border-slate-100">
                {String(h).padStart(2, "0")}:00
              </div>
            ))}
          </div>
          {days.map((d) => {
            const dateStr = d.toISOString().slice(0, 10);
            const dayBookings = data.filter((b: any) => b.date === dateStr);
            return (
              <div key={dateStr} className="border-r border-slate-100 relative">
                {HOURS.map((h) => (
                  <div key={h} className="h-14 border-b border-slate-100" />
                ))}
                {dayBookings.map((b: any) => {
                  const [hh, mm] = b.start_time.split(":");
                  const [eh, em] = b.end_time.split(":");
                  const startMin = parseInt(hh) * 60 + parseInt(mm) - HOURS[0] * 60;
                  const endMin = parseInt(eh) * 60 + parseInt(em) - HOURS[0] * 60;
                  if (endMin <= 0 || startMin >= HOURS.length * 60) return null;
                  const top = Math.max(0, (startMin / 60) * 56);
                  const height = Math.max(20, ((endMin - startMin) / 60) * 56);
                  return (
                    <div
                      key={b.id}
                      title={`${b.user_full_name} — ${b.service_name}`}
                      className={`absolute left-1 right-1 rounded-md border px-2 py-1 text-xs ${STATUS_BG[b.status] || "bg-slate-100"}`}
                      style={{ top, height }}
                    >
                      <div className="font-medium truncate">{b.service_name}</div>
                      <div className="truncate opacity-80">{b.user_full_name}</div>
                    </div>
                  );
                })}
              </div>
            );
          })}
        </div>
      </div>
    </>
  );
}
