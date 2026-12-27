"use client";

import React, { useRef } from "react";
import { motion, useMotionValue, useSpring, type HTMLMotionProps } from "framer-motion";

export const SPRING_PHYSICS = {
  type: "spring" as const,
  stiffness: 150,
  damping: 22,
};

export function BentoSurface({
  children,
  className = "",
  delay = 0,
  ...props
}: HTMLMotionProps<"div"> & { delay?: number }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ ...SPRING_PHYSICS, delay }}
      className={`rounded-2xl border border-slate-200/90 bg-white p-4 sm:p-5 shadow-[0_4px_20px_-10px_rgba(15,61,62,0.08)] ${className}`}
      {...props}
    >
      {children}
    </motion.div>
  );
}

export const LivePulseDot = React.memo(function LivePulseDot({
  active = true,
}: {
  active?: boolean;
}) {
  return (
    <span className="relative flex h-2 w-2">
      {active && (
        <motion.span
          animate={{ scale: [1, 1.9, 1], opacity: [0.7, 0, 0.7] }}
          transition={{ duration: 2.2, repeat: Infinity, ease: "easeInOut" }}
          className="absolute inline-flex h-full w-full rounded-full bg-[#0d7c66]"
        />
      )}
      <span
        className={`relative inline-flex h-2 w-2 rounded-full ${
          active ? "bg-[#0d7c66]" : "bg-slate-400"
        }`}
      />
    </span>
  );
});

export function MagneticButton({
  children,
  className = "",
  onClick,
}: {
  children: React.ReactNode;
  className?: string;
  onClick?: () => void;
}) {
  const ref = useRef<HTMLDivElement>(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const springX = useSpring(x, { stiffness: 200, damping: 20 });
  const springY = useSpring(y, { stiffness: 200, damping: 20 });

  function handleMouseMove(e: React.MouseEvent<HTMLDivElement>) {
    if (!ref.current) return;
    const rect = ref.current.getBoundingClientRect();
    x.set((e.clientX - (rect.left + rect.width / 2)) * 0.12);
    y.set((e.clientY - (rect.top + rect.height / 2)) * 0.12);
  }

  function handleMouseLeave() {
    x.set(0);
    y.set(0);
  }

  return (
    <motion.div
      ref={ref}
      style={{ x: springX, y: springY }}
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      onClick={onClick}
      whileTap={{ scale: 0.98 }}
      className={`inline-block ${className}`}
    >
      {children}
    </motion.div>
  );
}

export function SkeletonBlock({ className = "" }: { className?: string }) {
  return <div aria-hidden="true" className={`skeleton-shimmer rounded-xl ${className}`} />;
}

export function BenchmarkSkeleton() {
  return (
    <div className="space-y-4" aria-busy="true" aria-label="Memuat data perbandingan">
      <div className="flex flex-wrap items-end justify-between gap-2">
        <div className="space-y-1.5">
          <SkeletonBlock className="h-7 w-64" />
          <SkeletonBlock className="h-4 w-80 max-w-full" />
        </div>
        <SkeletonBlock className="h-7 w-24 rounded-full" />
      </div>

      <div className="grid grid-cols-1 overflow-hidden rounded-2xl border border-slate-200 bg-white lg:grid-cols-12">
        <div className="space-y-4 p-4 sm:p-5 lg:col-span-7">
          <div className="grid grid-cols-2 gap-3 border-b border-slate-200 pb-3.5 sm:grid-cols-3">
            <SkeletonBlock className="h-12 w-full" />
            <SkeletonBlock className="h-12 w-full" />
            <SkeletonBlock className="h-12 w-full" />
          </div>
          <div className="space-y-2.5">
            <SkeletonBlock className="h-4 w-full" />
            <SkeletonBlock className="h-4 w-5/6" />
            <SkeletonBlock className="h-4 w-4/6" />
          </div>
        </div>
        <div className="border-t border-slate-200 bg-[#eef5f3] p-4 sm:p-5 lg:col-span-5 lg:border-l lg:border-t-0">
          <SkeletonBlock className="h-32 w-full" />
        </div>
      </div>
    </div>
  );
}

export function DetailSkeleton() {
  return (
    <div className="space-y-4" aria-busy="true" aria-label="Memuat detail">
      <div className="flex items-center justify-between gap-3">
        <SkeletonBlock className="h-8 w-56" />
        <SkeletonBlock className="h-9 w-28" />
      </div>
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <SkeletonBlock className="h-72 lg:col-span-5" />
        <SkeletonBlock className="h-72 lg:col-span-7" />
      </div>
    </div>
  );
}
