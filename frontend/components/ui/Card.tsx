import { cn } from "@/lib/utils";

export function Card({
  children, className, style,
}: {
  children: React.ReactNode;
  className?: string;
  style?: React.CSSProperties;
}) {
  return <div className={cn("card", className)} style={style}>{children}</div>;
}

export function CardHeader({
  title, subtitle, action,
}: {
  title: string;
  subtitle?: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="flex items-start justify-between gap-4 border-b border-line px-5 py-4">
      <div>
        <h3 className="font-mono text-xs uppercase tracking-[0.14em] text-muted">{title}</h3>
        {subtitle && <p className="mt-1 text-sm text-soft">{subtitle}</p>}
      </div>
      {action}
    </div>
  );
}
