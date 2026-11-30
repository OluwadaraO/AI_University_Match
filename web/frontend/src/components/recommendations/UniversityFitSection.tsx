import {
  Compass,
  CheckCircle2,
  CircleHelp,
  XCircle,
} from "lucide-react";

import type {
  UniversityFit,
} from "../../types/recommendation";

type Props = {
  fit: UniversityFit;
};

function PreferenceMatch({
  label,
  match,
}: {
  label: string;
  match: boolean | null;
}) {
  const Icon =
    match === true
      ? CheckCircle2
      : match === false
        ? XCircle
        : CircleHelp;

  const color =
    match === true
      ? "text-emerald-700"
      : match === false
        ? "text-amber-700"
        : "text-gray-400";

  return (
    <div className="flex items-center justify-between gap-3">
      <span className="text-sm text-gray-600">
        {label}
      </span>

      <span
        className={`flex items-center gap-1.5 text-xs font-medium ${color}`}
      >
        <Icon size={15} />

        {match === true
          ? "Matches"
          : match === false
            ? "Does not match"
            : "Not evaluated"}
      </span>
    </div>
  );
}

export default function UniversityFitSection({
  fit,
}: Props) {
    const showFitScore = fit.fit_score !== null;
    return (
    <section className="border-b border-gray-100 p-6">
      <div className="flex items-center justify-between gap-3">

        <div className="flex items-center gap-2 text-[#123D35]">
          <Compass size={20} />

          <h3 className="font-semibold">
            Your university fit
          </h3>
        </div>

        {showFitScore && (
          <span className="text-xl font-semibold text-emerald-700">
            {fit.fit_score}%
          </span>
        )}
      </div>

      {showFitScore && (
        <>
          <div className="mt-4 h-2 overflow-hidden rounded-full bg-gray-100">
            <div
              className="h-full rounded-full bg-emerald-600 transition-all"
              style={{
                width: `${Math.max(
                  0,
                  Math.min(100, fit.fit_score ?? 0)
                )}%`,
              }}
            />
          </div>

          <p className="mt-2 text-xs text-gray-500">
            {fit.matched_preferences} of{" "}
            {fit.evaluated_preferences} evaluated
            preferences matched
          </p>
        </>
      )}

      <div className="mt-5 space-y-3">
        <PreferenceMatch
          label="Intended major"
          match={fit.major_match}
        />

        <PreferenceMatch
          label="Preferred location"
          match={fit.region_match}
        />

        {!showFitScore && (
        <div className="mt-3 rounded-lg bg-gray-50 p-3">
            <p className="text-xs font-medium text-gray-600">
            Overall preference score unavailable
            </p>

            {fit.evaluated_preferences > 0 && (
            <p className="mt-1 text-xs leading-5 text-gray-500">
                {fit.matched_preferences} of{" "}
                {fit.evaluated_preferences} evaluated preferences
                matched.
            </p>
            )}
        </div>
        )}
      </div>

      <p className="mt-4 text-sm leading-6 text-gray-500">
        {fit.explanation}
      </p>

      <p className="mt-2 text-xs text-gray-400">
        University fit measures how well a university matches
        your stated major and location preferences. It does not
        represent your probability of admission.
      </p>
    </section>
  );
}