import { create } from "zustand";
import { persist } from "zustand/middleware";
import { api } from "@/lib/api-client";
import { useUIStore, type DensityMode } from "@/stores/ui-store";

/**
 * P1 H4: Workbench 状态持久化 Store
 * 解决面板切换后表单状态蒸发问题（layout.tsx key={activePanel} 强制卸载重挂载）
 * - 使用 zustand/persist 将表单数据持久化到 localStorage
 * - 面板组件从 store 读写表单状态，切面板不丢失
 */

export interface ResearchFormState {
  strategy: string;
  symbol: string;
  capital: number;
  fee: number;
  start: string;
  end: string;
}

export interface ValidationFormState {
  strategy: string;
  symbol: string;
  method: string;
  optimize_trials: number;
  wfo_windows: number;
  capital: number;
}

export interface ChartViewState {
  symbol: string;
  timeframe: string;
  showVolume: boolean;
}

export interface SessionFormState {
  mode: "paper" | "sandbox" | "live";
  strategies: string[];
  symbol: string;
  timeframe: string;
  interval_seconds: number;
  capital: number;
}

interface WorkbenchState {
  // Research form persistence
  researchForm: ResearchFormState;
  setResearchForm: (form: Partial<ResearchFormState>) => void;
  resetResearchForm: () => void;

  // Validation form persistence
  validationForm: ValidationFormState;
  setValidationForm: (form: Partial<ValidationFormState>) => void;
  resetValidationForm: () => void;

  // Chart view persistence (UI-REV016): survives panel remount
  chartView: ChartViewState;
  setChartView: (view: Partial<ChartViewState>) => void;

  // Session form persistence (W3-PR5): survives panel switches & reloads
  sessionForm: SessionFormState;
  setSessionForm: (form: Partial<SessionFormState>) => void;
}

const DEFAULT_RESEARCH_FORM: ResearchFormState = {
  strategy: "trend_following",
  symbol: "BTC/USDT",
  capital: 10000,
  fee: 0.001,
  start: "2024-01-01",
  end: "",
};

const DEFAULT_CHART_VIEW: ChartViewState = {
  symbol: "BTC/USDT",
  timeframe: "1h",
  showVolume: true,
};

const DEFAULT_VALIDATION_FORM: ValidationFormState = {
  strategy: "trend_following",
  symbol: "BTC/USDT",
  method: "gate",
  optimize_trials: 50,
  wfo_windows: 4,
  capital: 10000,
};

const DEFAULT_SESSION_FORM: SessionFormState = {
  mode: "paper",
  strategies: ["trend_following"],
  symbol: "BTC/USDT",
  timeframe: "1h",
  interval_seconds: 60,
  capital: 10000,
};

let syncTimer: ReturnType<typeof setTimeout> | null = null;

export function scheduleWorkbenchServerSync(): void {
  if (syncTimer !== null) clearTimeout(syncTimer);
  syncTimer = setTimeout(() => {
    syncTimer = null;
    const wb = useWorkbenchStore.getState();
    const ui = useUIStore.getState();
    void api
      .saveWorkbenchState({
        theme: ui.theme,
        density: ui.density,
        researchForm: wb.researchForm,
        validationForm: wb.validationForm,
        chartView: wb.chartView,
        sessionForm: wb.sessionForm,
      })
      .catch(() => {
        /* localStorage retains instant state if backend sync fails */
      });
  }, 500);
}

export async function hydrateWorkbenchFromServer(): Promise<void> {
  try {
    const res = await api.getWorkbenchState();
    const remote = res?.state;
    if (!remote || typeof remote !== "object") return;
    if (remote.theme === "dark" || remote.theme === "light") {
      useUIStore.getState().setTheme(remote.theme);
    }
    if (remote.density === "compact" || remote.density === "comfortable") {
      useUIStore.getState().setDensity(remote.density as DensityMode);
    }
    const patch: Partial<WorkbenchState> = {};
    if (remote.researchForm && typeof remote.researchForm === "object") {
      patch.researchForm = {
        ...DEFAULT_RESEARCH_FORM,
        ...(remote.researchForm as Partial<ResearchFormState>),
      };
    }
    if (remote.validationForm && typeof remote.validationForm === "object") {
      patch.validationForm = {
        ...DEFAULT_VALIDATION_FORM,
        ...(remote.validationForm as Partial<ValidationFormState>),
      };
    }
    if (remote.chartView && typeof remote.chartView === "object") {
      patch.chartView = {
        ...DEFAULT_CHART_VIEW,
        ...(remote.chartView as Partial<ChartViewState>),
      };
    }
    if (remote.sessionForm && typeof remote.sessionForm === "object") {
      patch.sessionForm = {
        ...DEFAULT_SESSION_FORM,
        ...(remote.sessionForm as Partial<SessionFormState>),
      };
    }
    if (Object.keys(patch).length > 0) {
      useWorkbenchStore.setState(patch);
    }
  } catch {
    /* ignore hydration failures (offline or 401 before login) */
  }
}

export const useWorkbenchStore = create<WorkbenchState>()(
  persist(
    (set) => ({
      researchForm: { ...DEFAULT_RESEARCH_FORM },
      setResearchForm: (form) => {
        set((state) => ({ researchForm: { ...state.researchForm, ...form } }));
        scheduleWorkbenchServerSync();
      },
      resetResearchForm: () => {
        set({ researchForm: { ...DEFAULT_RESEARCH_FORM } });
        scheduleWorkbenchServerSync();
      },

      validationForm: { ...DEFAULT_VALIDATION_FORM },
      setValidationForm: (form) => {
        set((state) => ({ validationForm: { ...state.validationForm, ...form } }));
        scheduleWorkbenchServerSync();
      },
      resetValidationForm: () => {
        set({ validationForm: { ...DEFAULT_VALIDATION_FORM } });
        scheduleWorkbenchServerSync();
      },

      chartView: { ...DEFAULT_CHART_VIEW },
      setChartView: (view) => {
        set((state) => ({ chartView: { ...state.chartView, ...view } }));
        scheduleWorkbenchServerSync();
      },

      sessionForm: { ...DEFAULT_SESSION_FORM },
      setSessionForm: (form) => {
        set((state) => ({ sessionForm: { ...state.sessionForm, ...form } }));
        scheduleWorkbenchServerSync();
      },
    }),
    {
      name: "quantflow-workbench",
      partialize: (state) => ({
        researchForm: state.researchForm,
        validationForm: state.validationForm,
        // REV-019-RV7: chartView's own docstring promises persistence —
        // actually honor it so refresh keeps the user's symbol/timeframe.
        chartView: state.chartView,
        sessionForm: state.sessionForm,
      }),
      // REV-019-RV3: default merge is a shallow top-level spread — nested
      // forms from an older localStorage would silently drop NEW fields
      // (undefined -> NaN in requests). Field-level migration keeps new
      // defaults for missing keys.
      version: 2,
      migrate: (persisted, _version) => {
        const p = (persisted ?? {}) as Partial<
          Pick<WorkbenchState, "researchForm" | "validationForm" | "chartView" | "sessionForm">
        >;
        return {
          researchForm: { ...DEFAULT_RESEARCH_FORM, ...p.researchForm },
          validationForm: { ...DEFAULT_VALIDATION_FORM, ...p.validationForm },
          chartView: { ...DEFAULT_CHART_VIEW, ...p.chartView },
          sessionForm: { ...DEFAULT_SESSION_FORM, ...p.sessionForm },
        } as WorkbenchState;
      },
    },
  ),
);
