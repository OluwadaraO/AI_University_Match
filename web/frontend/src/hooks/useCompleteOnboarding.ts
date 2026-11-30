import { useState } from "react";
import { useNavigate } from "react-router-dom";

import { completeOnboarding } from "../services/api";

export function useCompleteOnboarding() {
  const navigate = useNavigate();

  const [completing, setCompleting] = useState(false);
  const [completionError, setCompletionError] = useState("");

  async function finishOnboarding() {
    setCompleting(true);
    setCompletionError("");

    try {
      await completeOnboarding();

      navigate("/home", { replace: true });
    } catch (err) {
      setCompletionError(
        err instanceof Error
          ? err.message
          : "Unable to complete onboarding."
      );
    } finally {
      setCompleting(false);
    }
  }

  return {
    finishOnboarding,
    completing,
    completionError,
  };
}