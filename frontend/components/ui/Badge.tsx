import { cn } from "@/lib/utils";

export function Badge({
  children, color, className,
}: {
  children: React.ReactNode;
  color?: string;
  className?: string;
}) {
  return (
    <span
      className={cn("badge", className)}
      style={color ? { color, borderColor: `${color}55` } : undefined}
    >
      {color && (
        <span
          className="inline-block h-1.5 w-1.5 rounded-full"
          style={{ background: color }}
        />
      )}
      {children}
    </span>
  );
}

// minor update 2811
