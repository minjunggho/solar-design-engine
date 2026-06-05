"use client";
import { ReactNode, useState } from "react";
import { cn } from "@/lib/utils";

export interface TabItem {
  key: string;
  label: string;
  content: ReactNode;
}

export function Tabs({ items, initial }: { items: TabItem[]; initial?: string }) {
  const [active, setActive] = useState(initial ?? items[0]?.key);
  return (
    <div>
      <div className="flex gap-1 border-b border-gray-200">
        {items.map((it) => (
          <button
            key={it.key}
            onClick={() => setActive(it.key)}
            className={cn(
              "relative px-4 py-2 text-sm font-medium transition-colors",
              active === it.key
                ? "text-solar"
                : "text-gray-500 hover:text-ink"
            )}
          >
            {it.label}
            {active === it.key && (
              <span className="absolute inset-x-0 -bottom-px h-0.5 bg-solar" />
            )}
          </button>
        ))}
      </div>
      <div className="py-4">{items.find((it) => it.key === active)?.content}</div>
    </div>
  );
}
