import { useQuery } from "@tanstack/react-query";
import { api } from "../api/client";
import PageHeader from "../components/PageHeader";

type ClientT = {
  id: number;
  telegram_id: number;
  full_name: string;
  phone?: string;
  username?: string;
  language: string;
  bookings_count: number;
  last_visit?: string;
};

export default function Clients() {
  const { data = [] } = useQuery<ClientT[]>({
    queryKey: ["users"],
    queryFn: async () => (await api.get("/users")).data,
  });

  return (
    <>
      <PageHeader title="Clients" subtitle="People who interacted with your bot" />
      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-left text-slate-500">
            <tr>
              <th className="px-4 py-2.5">Name</th>
              <th>Phone</th>
              <th>Telegram</th>
              <th>Lang</th>
              <th>Bookings</th>
              <th>Last visit</th>
            </tr>
          </thead>
          <tbody>
            {data.map((u) => (
              <tr key={u.id} className="border-t border-slate-100">
                <td className="px-4 py-2 font-medium">{u.full_name}</td>
                <td>{u.phone || "-"}</td>
                <td>{u.username ? `@${u.username}` : u.telegram_id}</td>
                <td className="uppercase text-xs text-slate-500">{u.language}</td>
                <td>{u.bookings_count}</td>
                <td className="text-slate-500">{u.last_visit ? new Date(u.last_visit).toLocaleString() : "-"}</td>
              </tr>
            ))}
            {data.length === 0 && (
              <tr>
                <td colSpan={6} className="px-4 py-6 text-center text-slate-400">
                  No clients yet
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </>
  );
}
