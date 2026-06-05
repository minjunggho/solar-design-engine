import { create } from "zustand";
import type {
  Design,
  Project,
  RoofSegment,
  SolarPanel,
} from "@/types";

interface DesignStore {
  currentProject: Project | null;
  designs: Design[];
  roofSegments: RoofSegment[];
  allPanels: SolarPanel[];
  selectedDesignId: string | null;
  isAnalyzing: boolean;
  isGeneratingDesigns: boolean;

  setCurrentProject: (project: Project | null) => void;
  setDesignData: (
    designs: Design[],
    roofSegments: RoofSegment[],
    panels: SolarPanel[]
  ) => void;
  selectDesign: (id: string) => void;
  setAnalyzing: (v: boolean) => void;
  setGenerating: (v: boolean) => void;
  reset: () => void;
}

export const useDesignStore = create<DesignStore>((set, get) => ({
  currentProject: null,
  designs: [],
  roofSegments: [],
  allPanels: [],
  selectedDesignId: null,
  isAnalyzing: false,
  isGeneratingDesigns: false,

  setCurrentProject: (project) => set({ currentProject: project }),
  setDesignData: (designs, roofSegments, panels) =>
    set({
      designs,
      roofSegments,
      allPanels: panels,
      selectedDesignId:
        designs.find((d) => d.is_active)?.id ?? designs[0]?.id ?? null,
    }),
  selectDesign: (id) => set({ selectedDesignId: id }),
  setAnalyzing: (v) => set({ isAnalyzing: v }),
  setGenerating: (v) => set({ isGeneratingDesigns: v }),
  reset: () =>
    set({
      currentProject: null,
      designs: [],
      roofSegments: [],
      allPanels: [],
      selectedDesignId: null,
    }),
}));

export function useSelectedDesign(): Design | null {
  const { designs, selectedDesignId } = useDesignStore();
  return designs.find((d) => d.id === selectedDesignId) ?? null;
}
