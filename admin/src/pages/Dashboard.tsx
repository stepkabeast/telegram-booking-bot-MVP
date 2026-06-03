import { useQuery } from "@tanstack/react-query";
import { CalendarCheck2, CircleDollarSign, TrendingDown, Users } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { api } from "../api/client";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";

type Stats = {
  total_bookings: number;
  confirmed_bookings: number;
  cancelled_bookings: number;
  revenue: number;
  cancellation_rate: number;
  popular_services: { name: string; count: number }[];
  bookings_per_day: { date: string; count: number }[];
};

export default function Dashboard() {
  const stats = useQuery<Stats>({
    queryKey: ["stats"],
    queryFn: async () => (await api.get("/bookings/stats")).data,
  });

  const todays = useQuery({
    queryKey: ["bookings-today"],
    queryFn: async () => {
      const today = new Date().toISOString().slice(0, 10);
      return (await api.get(`/bookings?date_from=${today}&date_to=${today}`)).data;
    },
  });

  return (
    <>
      <PageHeader title="Dashboard" subtitle="Quick overview of your business" />

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <Card
          title="Today's bookings"
          value={todays.data?.length ?? "—"}
          icon={<CalendarCheck2 size={18} />}
        />
        <Card
          title="Revenue (confirmed)"
          value={
            stats.data
              ? new Intl.NumberFormat().format(stats.data.revenue) + " UZS"
              : "—"
          }
          icon={<CircleDollarSign size={18} />}
        />
        <Card
          title="Total bookings"
          value={stats.data?.total_bookings ?? "—"}
          icon={<Users size={18} />}
        />
        <Card
          title="Cancellation rate"
          value={stats.data ? `${stats.data.cancellation_rate.toFixed(1)}%` : "—"}
          icon={<TrendingDown size={18} />}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <h3 className="font-semibold mb-4">Bookings per day (last 30)</h3>
          <div className="h-72">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={stats.data?.bookings_per_day ?? []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#eef2f7" />
                <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} allowDecimals={false} />
                <Tooltip />
                <Bar dataKey="count" fill="#0f172a" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
          <h3 className="font-semibold mb-4">Popular services</h3>
          <ul className="space-y-2 text-sm">
            {(stats.data?.popular_services ?? []).map((s) => (
              <li key={s.name} className="flex justify-between">
                <span className="text-slate-700">{s.name}</span>
                <span className="text-slate-500">{s.count}</span>
              </li>
            ))}
            {!stats.data?.popular_services?.length && (
              <li className="text-slate-400">No data yet</li>
            )}
          </ul>
        </div>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm mt-4">
        <h3 className="font-semibold mb-4">Today's bookings</h3>
        <table className="w-full text-sm">
          <thead className="text-left text-slate-500 border-b border-slate-200">
            <tr>
              <th className="py-2">Client</th>
              <th>Service</th>
              <th>Time</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {(todays.data ?? []).map((b: any) => (
              <tr key={b.id} className="border-b border-slate-100">
                <td className="py-2">{b.user_full_name || "-"}</td>
                <td>{b.service_name}</td>
                <td>{b.start_time?.slice(0, 5)}</td>
                <td>
                  <span className="px-2 py-0.5 rounded-full text-xs bg-slate-100">
                    {b.status}
                  </span>
                </td>
              </tr>
            ))}
            {todays.data && todays.data.length === 0 && (
              <tr>
                <td colSpan={4} className="py-4 text-slate-400 text-center">
                  No bookings today
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </>
  );
}
