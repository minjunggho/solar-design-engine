"use client";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { ArrowLeft, PencilRuler, Trash2 } from "lucide-react";
import { api, apiError } from "@/lib/api";
import type { Design, Project } from "@/types";
import { toast } from "@/store/toastStore";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { Card, CardBody, CardHeader } from "@/components/ui/Card";
import { Spinner } from "@/components/ui/Spinner";
import { Modal } from "@/components/ui/Modal";
import {
  STATUS_COLORS,
  STATUS_LABELS,
  DESIGN_LABELS,
  formatMoney,
  formatNumber,
} from "@/lib/utils";

const STATUSES = ["draft", "designed", "proposal_sent", "won", "lost"];

export default function ProjectDetailPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [project, setProject] = useState<Project | null>(null);
  const [designs, setDesigns] = useState<Design[]>([]);
  const [loading, setLoading] = useState(true);
  const [confirmDelete, setConfirmDelete] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const [{ data: p }, { data: d }] = await Promise.all([
          api.get<Project>(`/projects/${id}`),
          api.get<Design[]>(`/projects/${id}/designs`),
        ]);
        setProject(p);
        setDesigns(d);
      } catch (e) {
        toast.error(apiError(e));
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [id]);

  const updateStatus = async (status: string) => {
    try {
      const { data } = await api.put<Project>(`/projects/${id}`, { status });
      setProject(data);
      toast.success("Status updated");
    } catch (e) {
      toast.error(apiError(e));
    }
  };

  const remove = async () => {
    try {
      await api.delete(`/projects/${id}`);
      toast.success("Project deleted");
      router.push("/projects");
    } catch (e) {
      toast.error(apiError(e));
    }
  };

  if (loading) {
    return (
      <div className="flex h-96 items-center justify-center">
        <Spinner />
      </div>
    );
  }
  if (!project) return null;

  const active = designs.find((d) => d.is_active) ?? designs[0];

  return (
    <div className="mx-auto max-w-4xl px-8 py-8">
      <button
        onClick={() => router.push("/projects")}
        className="mb-4 flex items-center gap-1 text-sm text-gray-500 hover:text-ink"
      >
        <ArrowLeft size={16} /> Back to projects
      </button>

      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-semibold text-ink">{project.customer_name}</h1>
          <p className="text-sm text-gray-500">{project.address}</p>
          {project.customer_email && (
            <p className="text-sm text-gray-400">{project.customer_email}</p>
          )}
        </div>
        <div className="flex items-center gap-2">
          <select
            value={project.status}
            onChange={(e) => updateStatus(e.target.value)}
            className="rounded-lg border border-gray-300 px-3 py-2 text-sm"
          >
            {STATUSES.map((s) => (
              <option key={s} value={s}>
                {STATUS_LABELS[s]}
              </option>
            ))}
          </select>
          <Badge className={STATUS_COLORS[project.status]}>
            {STATUS_LABELS[project.status]}
          </Badge>
        </div>
      </div>

      <div className="mt-6 grid grid-cols-1 gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <h2 className="font-medium text-ink">Active Design</h2>
              <Link href={`/projects/${id}/design`}>
                <Button size="sm" variant="outline">
                  <PencilRuler size={14} /> Go to Design
                </Button>
              </Link>
            </div>
          </CardHeader>
          <CardBody>
            {active ? (
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-500">Type</span>
                  <span className="font-medium text-ink">{DESIGN_LABELS[active.design_type]}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">System size</span>
                  <span className="font-medium text-ink">{active.system_kw.toFixed(1)} kW</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-500">Annual production</span>
                  <span className="font-medium text-ink">{formatNumber(active.annual_kwh)} kWh</span>
                </div>
                {active.financials_json && (
                  <div className="flex justify-between">
                    <span className="text-gray-500">25-yr savings</span>
                    <span className="font-medium text-ink">
                      {formatMoney(active.financials_json.lifetime_savings_25yr)}
                    </span>
                  </div>
                )}
              </div>
            ) : (
              <p className="text-sm text-gray-500">
                No design yet.{" "}
                <Link href={`/projects/${id}/design`} className="text-solar hover:underline">
                  Create one
                </Link>
                .
              </p>
            )}
          </CardBody>
        </Card>

        <Card>
          <CardHeader>
            <h2 className="font-medium text-ink">Notes</h2>
          </CardHeader>
          <CardBody>
            <p className="text-sm text-gray-600">{project.notes || "No notes."}</p>
          </CardBody>
        </Card>
      </div>

      <div className="mt-8 flex justify-end">
        <Button variant="danger" onClick={() => setConfirmDelete(true)}>
          <Trash2 size={16} /> Delete project
        </Button>
      </div>

      <Modal open={confirmDelete} onClose={() => setConfirmDelete(false)} title="Delete project?">
        <p className="text-sm text-gray-600">
          This permanently removes the project, its designs, and any proposals. This cannot be undone.
        </p>
        <div className="mt-4 flex justify-end gap-3">
          <Button variant="outline" onClick={() => setConfirmDelete(false)}>
            Cancel
          </Button>
          <Button variant="danger" onClick={remove}>
            Delete
          </Button>
        </div>
      </Modal>
    </div>
  );
}
