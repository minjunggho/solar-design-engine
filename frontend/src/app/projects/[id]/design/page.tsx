"use client";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { ArrowLeft, Sparkles, FileDown, MapPin } from "lucide-react";
import { api, apiError } from "@/lib/api";
import type { AutoDesignResponse, Design, Project } from "@/types";
import { useDesignStore, useSelectedDesign } from "@/store/designStore";
import { toast } from "@/store/toastStore";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { Spinner } from "@/components/ui/Spinner";
import { DesignCard } from "@/components/design/DesignCard";
import { DesignDetails } from "@/components/design/DesignDetails";
import { SolarMap } from "@/components/map/SolarMap";

export default function DesignPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const {
    currentProject,
    designs,
    allPanels,
    selectedDesignId,
    setCurrentProject,
    setDesignData,
    selectDesign,
    isGeneratingDesigns,
    setGenerating,
  } = useDesignStore();
  const selectedDesign = useSelectedDesign();

  const [loading, setLoading] = useState(true);
  const [monthlyBill, setMonthlyBill] = useState(200);
  const [rate, setRate] = useState(0.15);
  const [costPerWatt, setCostPerWatt] = useState(3.5);
  const [generatingPdf, setGeneratingPdf] = useState(false);

  useEffect(() => {
    async function load() {
      try {
        const { data: project } = await api.get<Project>(`/projects/${id}`);
        setCurrentProject(project);
        const { data: existing } = await api.get<Design[]>(`/projects/${id}/designs`);
        if (existing.length) {
          const panels = existing.find((d) => d.is_active)?.panels_json ?? existing[0].panels_json ?? [];
          setDesignData(existing, existing[0].roof_segments_json ?? [], panels);
        }
      } catch (e) {
        toast.error(apiError(e));
      } finally {
        setLoading(false);
      }
    }
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const generate = async () => {
    setGenerating(true);
    try {
      const { data } = await api.post<AutoDesignResponse>("/solar/auto-design", {
        project_id: id,
        monthly_bill: monthlyBill,
        electricity_rate: rate,
        system_cost_per_watt: costPerWatt,
      });
      setDesignData(data.designs, data.roof_segments, data.panels);
      toast.success("3 designs generated");
    } catch (e) {
      toast.error(apiError(e));
    } finally {
      setGenerating(false);
    }
  };

  const onSelect = async (design: Design) => {
    selectDesign(design.id);
    try {
      await api.post("/solar/select-design", { design_id: design.id });
    } catch (e) {
      toast.error(apiError(e));
    }
  };

  const generatePdf = async () => {
    if (!selectedDesign) return;
    setGeneratingPdf(true);
    try {
      const { data } = await api.post("/proposals/generate", { design_id: selectedDesign.id });
      const res = await api.get(data.pdf_url.replace("/api/v1", ""), { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([res.data], { type: "application/pdf" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = "solar_proposal.pdf";
      a.click();
      window.URL.revokeObjectURL(url);
      toast.success("Proposal downloaded");
    } catch (e) {
      toast.error(apiError(e));
    } finally {
      setGeneratingPdf(false);
    }
  };

  // Panels to render on the map for the currently selected design.
  const mapPanels = selectedDesign?.panels_json ?? allPanels;

  if (loading) {
    return (
      <div className="flex h-screen items-center justify-center">
        <Spinner className="h-8 w-8" />
      </div>
    );
  }

  return (
    <div className="flex h-screen flex-col">
        <div className="flex items-center gap-3 border-b border-gray-200 bg-white px-6 py-3">
          <button onClick={() => router.push(`/projects/${id}`)} className="text-gray-500 hover:text-ink">
            <ArrowLeft size={20} />
          </button>
          <div>
            <h1 className="font-semibold text-ink">{currentProject?.customer_name}</h1>
            <p className="flex items-center gap-1 text-xs text-gray-500">
              <MapPin size={12} /> {currentProject?.address}
            </p>
          </div>
        </div>

        <div className="flex flex-1 overflow-hidden">
          {/* Left: controls + results */}
          <div className="w-[42%] overflow-y-auto border-r border-gray-200 bg-surface p-6">
            <div className="rounded-xl border border-gray-200 bg-white p-4">
              <h2 className="mb-3 font-medium text-ink">Design Inputs</h2>
              <div className="space-y-3">
                <Input
                  label="Monthly electricity bill ($)"
                  type="number"
                  value={monthlyBill}
                  onChange={(e) => setMonthlyBill(Number(e.target.value))}
                />
                <Input
                  label="Electricity rate ($/kWh)"
                  type="number"
                  step="0.01"
                  value={rate}
                  onChange={(e) => setRate(Number(e.target.value))}
                />
                <Input
                  label="System cost ($/watt)"
                  type="number"
                  step="0.1"
                  value={costPerWatt}
                  onChange={(e) => setCostPerWatt(Number(e.target.value))}
                />
                <Button onClick={generate} loading={isGeneratingDesigns} className="w-full" size="lg">
                  <Sparkles size={18} /> Generate Auto-Design
                </Button>
                {isGeneratingDesigns && (
                  <p className="text-center text-xs text-gray-500">
                    Analyzing roof… This may take a few seconds.
                  </p>
                )}
              </div>
            </div>

            {designs.length > 0 && (
              <>
                <h2 className="mb-3 mt-6 font-medium text-ink">Design Options</h2>
                <div className="space-y-3">
                  {designs.map((d) => (
                    <DesignCard
                      key={d.id}
                      design={d}
                      selected={d.id === selectedDesignId}
                      onSelect={() => onSelect(d)}
                    />
                  ))}
                </div>
                {selectedDesign && (
                  <div className="mt-6 rounded-xl border border-gray-200 bg-white p-4">
                    <DesignDetails design={selectedDesign} />
                  </div>
                )}
              </>
            )}
          </div>

          {/* Right: map */}
          <div className="relative flex-1">
            <SolarMap
              latitude={currentProject?.latitude ?? 0}
              longitude={currentProject?.longitude ?? 0}
              panels={mapPanels}
            />
            {selectedDesign && (
              <div className="absolute bottom-4 left-1/2 flex -translate-x-1/2 gap-3 rounded-xl border border-gray-200 bg-white px-4 py-3 shadow-lg">
                <Button onClick={generatePdf} loading={generatingPdf}>
                  <FileDown size={18} /> Generate Proposal PDF
                </Button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
