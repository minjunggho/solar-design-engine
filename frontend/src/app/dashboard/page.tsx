"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { Plus, FolderKanban, PencilRuler, Send, Trophy } from "lucide-react";
import { api } from "@/lib/api";
import type { Project } from "@/types";
import { useAuthStore } from "@/store/authStore";
import { StatCard } from "@/components/ui/StatCard";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Card } from "@/components/ui/Card";
import { Spinner } from "@/components/ui/Spinner";
import { STATUS_COLORS, STATUS_LABELS } from "@/lib/utils";

export default function DashboardPage() {
  const user = useAuthStore((s) => s.user);
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get<Project[]>("/projects", { params: { limit: 100 } })
      .then((res) => setProjects(res.data))
      .finally(() => setLoading(false));
  }, []);

  const count = (s: string) => projects.filter((p) => p.status === s).length;
  const stats = [
    { icon: <FolderKanban size={20} />, label: "Total Projects", value: projects.length },
    { icon: <PencilRuler size={20} />, label: "Designed", value: count("designed") },
    { icon: <Send size={20} />, label: "Proposals Sent", value: count("proposal_sent") },
    { icon: <Trophy size={20} />, label: "Won", value: count("won") },
  ];

  return (
    <div className="mx-auto max-w-6xl px-8 py-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-ink">
            Welcome, {user?.full_name?.split(" ")[0] ?? "there"}
          </h1>
          <p className="text-sm text-gray-500">{user?.company_name}</p>
        </div>
        <Link href="/projects/new">
          <Button size="lg">
            <Plus size={18} /> New Project
          </Button>
        </Link>
      </div>

      <div className="mt-6 grid grid-cols-2 gap-4 md:grid-cols-4">
        {stats.map((s) => (
          <StatCard key={s.label} {...s} />
        ))}
      </div>

      <h2 className="mb-3 mt-8 text-lg font-semibold text-ink">Recent Projects</h2>
      <Card>
        {loading ? (
          <div className="flex justify-center py-10">
            <Spinner />
          </div>
        ) : projects.length === 0 ? (
          <div className="py-10 text-center text-sm text-gray-500">
            No projects yet. Create your first one.
          </div>
        ) : (
          <table className="w-full text-sm">
            <thead className="border-b border-gray-100 text-left text-gray-500">
              <tr>
                <th className="px-5 py-3 font-medium">Customer</th>
                <th className="px-5 py-3 font-medium">Address</th>
                <th className="px-5 py-3 font-medium">Status</th>
                <th className="px-5 py-3 font-medium">Designs</th>
              </tr>
            </thead>
            <tbody>
              {projects.slice(0, 5).map((p) => (
                <tr key={p.id} className="border-b border-gray-50 hover:bg-gray-50">
                  <td className="px-5 py-3">
                    <Link href={`/projects/${p.id}`} className="font-medium text-ink hover:text-solar">
                      {p.customer_name}
                    </Link>
                  </td>
                  <td className="px-5 py-3 text-gray-500">{p.address}</td>
                  <td className="px-5 py-3">
                    <Badge className={STATUS_COLORS[p.status]}>{STATUS_LABELS[p.status]}</Badge>
                  </td>
                  <td className="px-5 py-3 text-gray-500">{p.design_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </Card>
    </div>
  );
}
