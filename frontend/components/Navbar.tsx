"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  Activity,
  BarChart3,
  LayoutDashboard,
  LogIn,
  LogOut,
  Menu,
  Receipt,
  ScanLine,
  X,
} from "lucide-react";
import { clearToken, getToken } from "@/services/api";
import { SPRING_PHYSICS } from "@/components/MotionPrimitives";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/receipts/upload", label: "Scan Struk", icon: ScanLine },
  { href: "/transactions", label: "Transaksi", icon: Receipt },
  { href: "/reports", label: "Laporan", icon: BarChart3 },
  { href: "/monitoring", label: "Monitoring", icon: Activity },
  { href: "/csr", label: "CSR", icon: null },
  { href: "/ssr", label: "SSR", icon: null },
];

export default function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const [hasToken, setHasToken] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    setHasToken(Boolean(getToken()));
    setMobileOpen(false);
  }, [pathname]);

  function handleLogout() {
    clearToken();
    setHasToken(false);
    router.push("/login");
  }

  return (
    <header className="sticky top-0 z-30 border-b border-[#b8bc7f]/20 bg-[#2e3105]/90 backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-3 px-3 py-2.5 sm:px-5">
        <Link href="/dashboard" className="flex items-center gap-2 tracking-tight">
          <span className="flex h-7 w-7 items-center justify-center rounded-full bg-[#dfe777] text-[#2e3105]">
            <ScanLine className="h-3.5 w-3.5" strokeWidth={2.4} />
          </span>
          <span className="text-base font-bold uppercase tracking-wider text-[#feffe9]">StrukIn</span>
        </Link>

        {/* Desktop Nav */}
        <nav className="hidden items-center gap-1 text-sm md:flex">
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            const Icon = item.icon;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`relative flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-xs font-semibold transition-colors ${
                  active ? "text-[#2e3105]" : "text-[#b8bc7f] hover:text-[#feffe9]"
                }`}
              >
                {active && (
                  <motion.span
                    layoutId="activeNavPill"
                    transition={SPRING_PHYSICS}
                    className="absolute inset-0 -z-10 rounded-full bg-[#dfe777]"
                  />
                )}
                {Icon && <Icon className="h-3.5 w-3.5" strokeWidth={1.9} />}
                <span>{item.label}</span>
              </Link>
            );
          })}

          {hasToken ? (
            <button
              onClick={handleLogout}
              className="ml-2 flex items-center gap-1.5 rounded-full border border-[#b8bc7f]/35 bg-[#383c07] px-3.5 py-1.5 text-xs font-semibold text-[#feffe9] transition hover:border-[#dfe777] hover:text-[#dfe777] active:scale-[0.98]"
            >
              <LogOut className="h-3.5 w-3.5" strokeWidth={1.9} />
              <span>Keluar</span>
            </button>
          ) : (
            <Link
              href="/login"
              className="ml-2 flex items-center gap-1.5 rounded-full bg-[#dfe777] px-4 py-1.5 text-xs font-bold text-[#2e3105] transition hover:bg-[#fffdc1] active:scale-[0.98]"
            >
              <LogIn className="h-3.5 w-3.5" strokeWidth={2} />
              <span>Masuk</span>
            </Link>
          )}
        </nav>

        {/* Mobile Menu Button */}
        <button
          type="button"
          onClick={() => setMobileOpen((prev) => !prev)}
          aria-label="Toggle navigasi"
          className="flex h-9 w-9 items-center justify-center rounded-full border border-[#b8bc7f]/30 bg-[#383c07] text-[#feffe9] md:hidden"
        >
          {mobileOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
        </button>
      </div>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {mobileOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            transition={{ duration: 0.2 }}
            className="overflow-hidden border-t border-[#b8bc7f]/20 bg-[#383c07] md:hidden"
          >
            <div className="flex flex-col gap-1 px-3 py-3">
              {NAV_ITEMS.map((item) => {
                const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
                const Icon = item.icon;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`flex items-center gap-2 rounded-full px-3.5 py-2 text-sm font-semibold ${
                      active ? "bg-[#dfe777] text-[#2e3105]" : "text-[#feffe9] hover:bg-[#424709]"
                    }`}
                  >
                    {Icon && <Icon className="h-4 w-4" strokeWidth={1.9} />}
                    <span>{item.label}</span>
                  </Link>
                );
              })}

              {hasToken ? (
                <button
                  onClick={handleLogout}
                  className="mt-1 flex items-center gap-2 rounded-full border border-[#b8bc7f]/35 px-3.5 py-2 text-sm font-semibold text-[#feffe9]"
                >
                  <LogOut className="h-4 w-4" />
                  <span>Keluar</span>
                </button>
              ) : (
                <Link
                  href="/login"
                  className="mt-1 flex items-center gap-2 rounded-full bg-[#dfe777] px-3.5 py-2 text-sm font-bold text-[#2e3105]"
                >
                  <LogIn className="h-4 w-4" />
                  <span>Masuk</span>
                </Link>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}
