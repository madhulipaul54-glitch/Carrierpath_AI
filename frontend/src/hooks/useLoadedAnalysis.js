import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { analysisService } from "../services/analysisService";
import { useAnalysis } from "./useAnalysis";
import { extractApiError } from "../utils/formatters";

export function useLoadedAnalysis() {
  const { analysisId } = useParams();
  const { currentAnalysis, setCurrentAnalysis } = useAnalysis();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let mounted = true;
    const targetId = analysisId ? Number(analysisId) : null;

    if (targetId && currentAnalysis?.id === targetId) {
      return;
    }

    (async () => {
      setLoading(true);
      setError("");
      try {
        if (targetId) {
          const data = await analysisService.getAnalysis(targetId);
          if (mounted) setCurrentAnalysis(data);
        } else if (!currentAnalysis) {
          const history = await analysisService.getHistory();
          if (history.length > 0) {
            const latest = await analysisService.getAnalysis(history[0].analysis_id);
            if (mounted) setCurrentAnalysis(latest);
          }
        }
      } catch (err) {
        if (mounted) setError(extractApiError(err, "Unable to load analysis details."));
      } finally {
        if (mounted) setLoading(false);
      }
    })();

    return () => {
      mounted = false;
    };
  }, [analysisId, currentAnalysis, setCurrentAnalysis]);

  return { analysis: currentAnalysis, loading, error, setError };
}
