"use client";

import { useTheme } from "next-themes";
import { Moon, Sun } from "lucide-react";
import { useEffect, useState } from "react";
import { cn } from "@/lib/utils";

export function ThemeToggle() {
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <button className="flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm text-soft hover:bg-surface-2/60 hover:text-bright transition-colors">
        <div className="h-[17px] w-[17px] animate-pulse bg-muted rounded-full" />
        <span className="opacity-0">Toggle Theme</span>
      </button>
    );
  }

  const isDark = theme === "dark";

  return (
    <button
      onClick={() => setTheme(isDark ? "light" : "dark")}
      className={cn(
        "group flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm transition-colors",
        "text-soft hover:bg-surface-2/60 hover:text-bright"
      )}
    >
      {isDark ? (
        <Sun size={17} className="text-muted group-hover:text-soft" />
      ) : (
        <Moon size={17} className="text-muted group-hover:text-soft" />
      )}
      {isDark ? "Light Mode" : "Dark Mode"}
    </button>
  );
}
