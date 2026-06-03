import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  CalendarDays,
  ClipboardList,
  Home,
  LogOut,
  Scissors,
  Settings as SettingsIcon,
  Users,
  UserCog,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";

const items = [
  { to: "/", label: "Dashboard", icon: Home, end: true },
  { to: "/bookings", label: "Bookings", icon: ClipboardList },
  { to: "/calendar", label: "Calendar", icon: CalendarDays },
  { to: "/services", label: "Services", icon: Scissors },
  { to: "/staff", label: "Staff", icon: UserCog },
  { to: "/clients", label: "Clients", icon: Users },
  { to: "/settings", label: "Settings", icon: SettingsIcon },
];

export default function Layout() {
  const { logout } = useAuth();
  const nav = useNavigate();

  return (
    <div className="flex min-h-screen">
      <aside className="w-60 bg-slate-900 text-slate-100 flex flex-col">
        <div className="px-5 py-5 text-lg font-semibold tracking-wide border-b border-slate-800">
          Booking Admin
        </div>
        <nav className="flex-1 py-3">
          {items.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `flex items-center gap-3 px-5 py-2.5 text-sm transition ${
                  isActive ? "bg-slate-800 text-white" : "text-slate-300 hover:bg-slate-800/60"
                }`
              }
            >
              <Icon size={18} />
              {label}
            </NavLink>
          ))}
        </nav>
        <button
          onClick={() => {
            logout();
            nav("/login");
          }}
          className="flex items-center gap-3 px-5 py-3 border-t border-slate-800 text-sm text-slate-300 hover:bg-slate-800/60"
        >
          <LogOut size={18} /> Logout
        </button>
      </aside>
      <main className="flex-1 p-8 overflow-auto">
        <Outlet />
      </main>
    </div>
  );
}
