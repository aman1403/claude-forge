"use client";

import type { SkillInfo } from "../lib/types";

interface SidebarSkillsProps {
  skills: SkillInfo[];
  onSelectSkill: (name: string) => void;
  isActive: boolean;
}

export function SidebarSkills({ skills, onSelectSkill, isActive }: SidebarSkillsProps) {
  if (skills.length === 0) {
    return (
      <p className="text-xs text-center py-8" style={{ color: "var(--bspk-muted)" }}>
        No skills yet
      </p>
    );
  }

  return (
    <div className="space-y-1">
      {skills.map((s) => (
        <button
          key={s.name}
          disabled={isActive}
          onClick={() => onSelectSkill(s.name)}
          className="w-full px-3 py-2 rounded-lg text-xs text-left transition-colors hover:opacity-80 disabled:opacity-40 disabled:cursor-not-allowed"
          style={{
            background: "var(--bspk-surface2)",
            color: "var(--bspk-text)",
            border: "1px solid var(--bspk-border)",
          }}
        >
          <div className="font-medium" style={{ color: "var(--bspk-teal)" }}>
            {s.name}
          </div>
          <div style={{ color: "var(--bspk-muted)", fontSize: "10px" }}>
            {s.description?.slice(0, 60)}
            {(s.description?.length || 0) > 60 ? "..." : ""}
          </div>
        </button>
      ))}
    </div>
  );
}
