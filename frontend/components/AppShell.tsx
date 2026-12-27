"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import {
  Activity,
  BarChart3,
  ChevronLeft,
  ChevronRight,
  Cpu,
  LayoutDashboard,
  LogIn,
  LogOut,
  Menu,
  Receipt,
  ScanLine,
  Server,
  User as UserIcon,
  X,
} from "lucide-react";
import { api, clearToken, getToken } from "@/services/api";
import type { User } from "@/types";

const MAIN_NAV = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/receipts/upload", label: "Scan Struk", icon: ScanLine },
  { href: "/transactions", label: "Transaksi", icon: Receipt },
  { href: "/reports", label: "Laporan & PDF", icon: BarChart3 },
];

const LAB_NAV = [
  { href: "/monitoring", label: "Monitoring WS", icon: Activity },
  { href: "/csr", label: "Mode CSR", icon: Cpu },
  { href: "/ssr", label: "Mode SSR", icon: Server },
];

export default function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [hasToken, setHasToken] = useState(false);
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const token = getToken();
    setHasToken(Boolean(token));
    setMobileOpen(false);
    if (token && !user) {
      api
        .me()
        .then((u) => setUser(u))
        .catch(() => setUser(null));
    }
    if (!token) {
      setUser(null);
    }
  }, [pathname]); // eslint-disable-line react-hooks/exhaustive-deps

  function handleLogout() {
    clearToken();
    setHasToken(false);
    setUser(null);
    router.push("/login");
  }

  const isAuthRoute = pathname === "/login" || pathname === "/register";

  if (isAuthRoute) {
    return (
      <div className="min-h-[100dvh] bg-[#f5f7f6] text-slate-900">
        <header className="border-b border-slate-200/80 bg-white/90 backdrop-blur-md">
          <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
            <Link href="/dashboard" className="flex items-center gap-2.5">
              <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#0f3d3e] text-white">
                <ScanLine className="h-4 w-4" strokeWidth={2.2} />
              </span>
              <div>
                <span className="text-base font-bold tracking-tight text-[#0f3d3e]">StrukIn</span>
                <span className="ml-2 hidden text-xs text-slate-500 sm:inline">
                  Foto Struk, Jadi Laporan Keuangan
                </span>
              </div>
            </Link>
            <div className="flex items-center gap-2">
              <Link
                href="/csr"
                className="rounded-lg px-3 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-100"
              >
                CSR
              </Link>
              <Link
                href="/ssr"
                className="rounded-lg px-3 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-100"
              >
                SSR
              </Link>
            </div>
          </div>
        </header>
        <main className="mx-auto max-w-6xl px-4 py-8 sm:px-6">{children}</main>
      </div>
    );
  }

  const renderNavLink = (
    item: { href: string; label: string; icon: React.ElementType },
    isCollapsed: boolean
  ) => {
    const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
    const Icon = item.icon;
    return (
      <Link
        key={item.href}
        href={item.href}
        title={isCollapsed ? item.label : undefined}
        className={`relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors ${
          active
            ? "bg-[#0f3d3e] text-white shadow-sm"
            : "text-slate-600 hover:bg-slate-100 hover:text-[#0f3d3e]"
        } ${isCollapsed ? "justify-center px-2" : ""}`}
      >
        <Icon className="h-4 w-4 shrink-0" strokeWidth={active ? 2.2 : 1.9} />
        {!isCollapsed && <span className="truncate">{item.label}</span>}
      </Link>
    );
  };

  return (
    <div className="flex min-h-[100dvh] bg-[#f5f7f6] text-slate-900">
      {/* Desktop Collapsible Sidebar */}
      <aside
        className={`hidden shrink-0 flex-col border-r border-slate-200/90 bg-white transition-all duration-200 lg:flex ${
          collapsed ? "w-[74px]" : "w-64"
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-slate-100 px-4">
          <Link href="/dashboard" className="flex items-center gap-2.5 overflow-hidden">
            <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#0f3d3e] text-white">
              <ScanLine className="h-4 w-4" strokeWidth={2.2} />
            </span>
            {!collapsed && (
              <div className="truncate">
                <p className="text-sm font-bold tracking-tight text-[#0f3d3e]">StrukIn</p>
                <p className="text-[11px] text-slate-500">Manajemen Keuangan</p>
              </div>
            )}
          </Link>
          <button
            type="button"
            onClick={() => setCollapsed((c) => !c)}
            aria-label={collapsed ? "Perluas sidebar" : "Perkecil sidebar"}
            className="flex h-7 w-7 items-center justify-center rounded-lg border border-slate-200 text-slate-500 hover:bg-slate-50 hover:text-slate-800"
          >
            {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
          </button>
        </div>

        <div className="flex flex-1 flex-col justify-between overflow-y-auto p-3">
          <div className="space-y-5">
            <div className="space-y-1">
              {!collapsed && (
                <p className="px-3 pb-1 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                  Menu Keuangan
                </p>
              )}
              {MAIN_NAV.map((item) => renderNavLink(item, collapsed))}
            </div>

            <div className="space-y-1 border-t border-slate-100 pt-4">
              {!collapsed && (
                <p className="px-3 pb-1 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                  Lab & Monitoring
                </p>
              )}
              {LAB_NAV.map((item) => renderNavLink(item, collapsed))}
            </div>
          </div>

          <div className="border-t border-slate-100 pt-3">
            {hasToken ? (
              <div className="space-y-2">
                {!collapsed && user && (
                  <div className="flex items-center gap-2.5 rounded-xl bg-[#eef5f3] px-3 py-2">
                    <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg bg-[#0d7c66] text-xs font-bold text-white">
                      {user.name.slice(0, 1).toUpperCase()}
                    </span>
                    <div className="min-w-0">
                      <p className="truncate text-xs font-semibold text-[#0f3d3e]">{user.name}</p>
                      <p className="truncate text-[11px] text-slate-500">{user.email}</p>
                    </div>
                  </div>
                )}
                <button
                  type="button"
                  onClick={handleLogout}
                  title={collapsed ? "Keluar" : undefined}
                  className={`flex w-full items-center gap-2.5 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-red-50 hover:border-red-200 hover:text-red-700 ${
                    collapsed ? "justify-center px-2" : ""
                  }`}
                >
                  <LogOut className="h-4 w-4 shrink-0" />
                  {!collapsed && <span>Keluar</span>}
                </button>
              </div>
            ) : (
              <Link
                href="/login"
                className={`flex w-full items-center gap-2.5 rounded-xl bg-[#0d7c66] px-3 py-2 text-xs font-semibold text-white hover:bg-[#0a6351] ${
                  collapsed ? "justify-center px-2" : ""
                }`}
              >
                <LogIn className="h-4 w-4 shrink-0" />
                {!collapsed && <span>Masuk Akun</span>}
              </Link>
            )}
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-slate-200/80 bg-white/90 px-4 backdrop-blur-md sm:px-6">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              aria-label="Buka menu"
              className="flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 text-slate-700 lg:hidden"
            >
              <Menu className="h-4 w-4" />
            </button>
            <Link href="/dashboard" className="flex items-center gap-2 lg:hidden">
              <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-[#0f3d3e] text-white">
                <ScanLine className="h-3.5 w-3.5" />
              </span>
              <span className="text-sm font-bold text-[#0f3d3e]">StrukIn</span>
            </Link>
            <p className="hidden text-xs font-medium text-slate-500 lg:block">
              StrukIn — Foto Struk, Jadi Laporan Keuangan
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Link
              href="/receipts/upload"
              className="inline-flex items-center gap-1.5 rounded-xl bg-[#0d7c66] px-3.5 py-2 text-xs font-semibold text-white shadow-sm transition hover:bg-[#0a6351] active:scale-[0.98]"
            >
              <ScanLine className="h-3.5 w-3.5" />
              <span>Scan Struk</span>
            </Link>
            {user && (
              <span className="hidden items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-700 sm:inline-flex">
                <UserIcon className="h-3.5 w-3.5 text-[#0d7c66]" />
                <span>{user.name}</span>
              </span>
            )}
          </div>
        </header>

        <main className="mx-auto w-full max-w-[1360px] flex-1 px-4 py-5 sm:px-6">
          {children}
        </main>
      </div>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            onClick={() => setMobileOpen(false)}
            className="fixed inset-0 bg-slate-900/40 backdrop-blur-[2px] transition-opacity"
          />
          <aside className="relative z-10 flex w-72 max-w-[85vw] flex-col bg-white shadow-2xl transition-transform duration-200">
            <div className="flex h-14 items-center justify-between border-b border-slate-100 px-4">
              <div className="flex items-center gap-2">
                <span className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#0f3d3e] text-white">
                  <ScanLine className="h-4 w-4" />
                </span>
                <span className="text-sm font-bold text-[#0f3d3e]">StrukIn</span>
              </div>
              <button
                type="button"
                onClick={() => setMobileOpen(false)}
                aria-label="Tutup menu"
                className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <div className="flex flex-1 flex-col justify-between overflow-y-auto p-3">
              <div className="space-y-4">
                <div className="space-y-1">
                  <p className="px-3 pb-1 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                    Menu Keuangan
                  </p>
                  {MAIN_NAV.map((item) => renderNavLink(item, false))}
                </div>
                <div className="space-y-1 border-t border-slate-100 pt-3">
                  <p className="px-3 pb-1 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                    Lab & Monitoring
                  </p>
                  {LAB_NAV.map((item) => renderNavLink(item, false))}
                </div>
              </div>
              <div className="border-t border-slate-100 pt-3">
                {hasToken ? (
                  <button
                    type="button"
                    onClick={handleLogout}
                    className="flex w-full items-center gap-2 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700"
                  >
                    <LogOut className="h-4 w-4" />
                    <span>Keluar</span>
                  </button>
                ) : (
                  <Link
                    href="/login"
                    className="flex w-full items-center gap-2 rounded-xl bg-[#0d7c66] px-3 py-2 text-xs font-semibold text-white"
                  >
                    <LogIn className="h-4 w-4" />
                    <span>Masuk Akun</span>
                  </Link>
                )}
              </div>
            </div>
          </aside>
        </div>
      )}
    </div>
  );
}
