import { useCallback, useEffect, useState } from "react";
import type { HealthState } from "../components/HealthStatusFeedback";
import { checkHealth } from "../services/healthService";

export function useHealthCheck() {
  const [state, setState] = useState<HealthState>({ status: "loading" });

  const runHealthCheck = useCallback(async () => {
    setState({ status: "loading" });
    try {
      const result = await checkHealth();
      setState({ status: "ok", data: result.data, elapsedMs: result.elapsedMs });
    } catch (error) {
      const message = error instanceof Error ? error.message : "Não foi possível consultar a API.";
      setState({ status: "error", message });
    }
  }, []);

  useEffect(() => {
    void runHealthCheck();
  }, [runHealthCheck]);

  return { state, runHealthCheck };
}
