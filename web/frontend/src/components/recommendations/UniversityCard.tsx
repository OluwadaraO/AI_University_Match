import {
  GraduationCap,
  MapPin,
  Sparkles,
  ExternalLink,
  CheckCircle2,
  CircleHelp,
  XCircle,
  Globe,
  BookOpen,
} from "lucide-react";

import type {
  AssessmentStatus,
  ProgramRecommendation,
} from "../../types/recommendation";

import UniversityFitSection from "./UniversityFitSection";
import FinancialAidSection from "./FinancialAidSection";
import DiscoveredInformationSection from "./DiscoveredInformationSection";
import AcademicAssessmentSummary from "./AcademicAssessmentSummary";

type Props = {
  recommendation: ProgramRecommendation;
};

const statusConfig = {
  SATISFIED: {
    label: "Requirement met",
    style: "bg-emerald-50 text-emerald-700",
    icon: CheckCircle2,
  },
  NOT_SATISFIED: {
    label: "Requirement not met",
    style: "bg-red-50 text-red-700",
    icon: XCircle,
  },
  UNKNOWN: {
    label: "More information needed",
    style: "bg-amber-50 text-amber-700",
    icon: CircleHelp,
  },
};

function StatusBadge({
  status,
}: {
  status: AssessmentStatus;
}) {
  const config = statusConfig[status];
  const Icon = config.icon;

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-medium ${config.style}`}
    >
      <Icon size={14} />
      {config.label}
    </span>
  );
}

function formatRequirement(type: string) {
  const labels: Record<string, string> = {
    minimum_credits: "Minimum WAEC credits",
    minimum_gpa: "Minimum GPA",
    minimum_percentage: "Minimum academic average",
  };

  return labels[type] ?? type.replaceAll("_", " ");
}

export default function UniversityCard({
  recommendation,
}: Props) {
  const isDiscovered =
    recommendation.recommendation_origin === "discovery";

  const assessments = [
    ...recommendation.subject_assessments,
    ...recommendation.aggregate_assessments,
  ];

  const metCount = assessments.filter(
    (assessment) => assessment.status === "SATISFIED"
  ).length;

  const unknownCount = assessments.filter(
    (assessment) => assessment.status === "UNKNOWN"
  ).length;

  const unmetCount = assessments.filter(
    (assessment) =>
      assessment.status === "NOT_SATISFIED"
  ).length;

  const aiExplanation = recommendation.ai_assessment
    ?.replace(/^Evaluation Status:.*$/im, "")
    .replace(/^\s*Explanation:\s*/i, "")
    .trim();

  return (
    <article className="overflow-hidden rounded-2xl border border-gray-200 bg-white shadow-sm">

      {/* University header */}
      <div className="border-b border-gray-100 p-6">

        {isDiscovered && (
          <div className="mb-4 inline-flex items-center gap-1.5 rounded-full bg-blue-50 px-3 py-1.5 text-xs font-medium text-blue-700">
            <Globe size={14} />
            Discovered through live search
          </div>
        )}

        <div className="flex items-start gap-4">
          <div className="rounded-xl bg-[#EAF3EF] p-3 text-[#123D35]">
            <GraduationCap size={28} />
          </div>

          <div className="min-w-0 flex-1">
            <h2 className="text-xl font-semibold text-[#172B26]">
              {recommendation.university_name}
            </h2>

            <p className="mt-1 text-sm text-gray-600">
              {recommendation.program_name}
            </p>

            <div className="mt-2 flex items-center gap-1.5 text-sm text-gray-500">
              <MapPin size={15} />

              {[
                recommendation.university_state,
                recommendation.university_country,
              ]
                .filter(Boolean)
                .join(", ")}
            </div>
          </div>
        </div>

        <div className="mt-5">
          <StatusBadge
            status={recommendation.academic_status}
          />
        </div>
      </div>

      {/* Preference matching */}
      {recommendation.university_fit && (
        <UniversityFitSection
          fit={recommendation.university_fit}
        />
      )}

      {/* Dynamically discovered information */}
      {isDiscovered && (
        <DiscoveredInformationSection
          recommendation={recommendation}
        />
      )}

    {/* Database-backed academic assessments */}
    {!isDiscovered && (
    <section className="border-b border-gray-100 p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-[#123D35]">
            <BookOpen size={20} />

            <h3 className="font-semibold">
            Academic requirements
            </h3>
        </div>

        <span className="text-xs text-gray-500">
            {assessments.length} recorded
        </span>
        </div>

        <AcademicAssessmentSummary
        metCount={metCount}
        unmetCount={unmetCount}
        unknownCount={unknownCount}
        />

        <div className="mt-4 rounded-xl bg-amber-50 p-4 text-sm leading-6 text-amber-800">
        These recorded admission requirements have been
        assessed against your available WAEC results.
        Meeting all recorded requirements does not
        guarantee admission.
        </div>

        {assessments.length === 0 && (
        <p className="mt-4 rounded-xl bg-gray-50 p-4 text-sm text-gray-500">
            Admission requirements are not yet
            available for this program.
        </p>
        )}

        <div className="mt-4 space-y-3">
        {/* Subject requirements */}
        {recommendation.subject_assessments.map(
            (assessment) => (
            <div
                key={assessment.subject_requirement_id}
                className="rounded-xl border border-gray-100 bg-gray-50 p-4"
            >
                <div className="flex flex-wrap items-center justify-between gap-2">
                <h4 className="font-medium text-gray-800">
                    {assessment.subject}
                </h4>

                <StatusBadge status={assessment.status} />
                </div>

                <span className="mt-2 block text-xs font-medium capitalize text-gray-500">
                {assessment.requirement_level} subject
                </span>

                <div className="mt-4 grid grid-cols-2 gap-3">
                <div className="rounded-lg border border-gray-100 bg-white p-3">
                    <p className="text-xs text-gray-500">
                    Your WAEC grade
                    </p>

                    <p className="mt-1 text-lg font-semibold text-[#123D35]">
                    {assessment.student_grade ??
                        "Not available"}
                    </p>
                </div>

                <div className="rounded-lg border border-gray-100 bg-white p-3">
                    <p className="text-xs text-gray-500">
                    Minimum required grade
                    </p>

                    <p className="mt-1 text-lg font-semibold text-gray-800">
                    {assessment.minimum_grade ??
                        "Not specified"}
                    </p>
                </div>
                </div>

                {assessment.minimum_years != null && (
                <p className="mt-3 text-sm text-gray-600">
                    Required coursework:{" "}
                    <strong>
                    {assessment.minimum_years} years
                    </strong>
                </p>
                )}

                {assessment.minimum_course_level && (
                <p className="mt-2 text-sm text-gray-600">
                    Required course level:{" "}
                    <strong>
                    {assessment.minimum_course_level}
                    </strong>
                </p>
                )}

                <div className="mt-4 rounded-lg bg-white p-3">
                <p className="text-xs font-semibold text-gray-700">
                    Your academic assessment
                </p>

                <p className="mt-1 text-sm leading-6 text-gray-600">
                    {assessment.reason}
                </p>
                </div>

                {assessment.sources.map((source) => (
                <div key={source.id} className="mt-3">
                    <a
                    href={source.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-2 text-sm font-medium text-emerald-700 hover:underline"
                    >
                    <ExternalLink
                        size={15}
                        className="shrink-0"
                    />

                    {source.title}
                    </a>

                    {source.evidence_text && (
                    <details className="mt-3">
                        <summary className="cursor-pointer text-xs font-medium text-gray-500">
                        View supporting evidence
                        </summary>

                        <blockquote className="mt-3 border-l-2 border-emerald-200 pl-3 text-xs leading-6 text-gray-600">
                        {source.evidence_text}
                        </blockquote>

                        <p className="mt-2 text-xs text-gray-400">
                        Verified: {source.verified_date}
                        </p>
                    </details>
                    )}
                </div>
                ))}
            </div>
            )
        )}

        {/* Aggregate requirements */}
        {recommendation.aggregate_assessments.map(
            (assessment) => (
            <div
                key={`${assessment.requirement_id}-${assessment.requirement_type}`}
                className="rounded-xl border border-gray-100 bg-gray-50 p-4"
            >
                <div className="flex flex-wrap items-center justify-between gap-2">
                <h4 className="font-medium text-gray-800">
                    {formatRequirement(
                    assessment.requirement_type
                    )}
                </h4>

                <StatusBadge status={assessment.status} />
                </div>

                <div className="mt-4 grid grid-cols-2 gap-3">
                <div className="rounded-lg border border-gray-100 bg-white p-3">
                    <p className="text-xs text-gray-500">
                    Your recorded value
                    </p>

                    <p className="mt-1 text-lg font-semibold text-[#123D35]">
                    {assessment.student_value ??
                        "Not available"}

                    {assessment.student_value != null &&
                        assessment.requirement_type ===
                        "minimum_percentage" &&
                        "%"}
                    </p>
                </div>

                <div className="rounded-lg border border-gray-100 bg-white p-3">
                    <p className="text-xs text-gray-500">
                    Minimum required
                    </p>

                    <p className="mt-1 text-lg font-semibold text-gray-800">
                    {assessment.required_value ??
                        "Not specified"}

                    {assessment.required_value != null &&
                        assessment.requirement_type ===
                        "minimum_percentage" &&
                        "%"}

                    {assessment.required_value != null &&
                        assessment.gpa_scale != null &&
                        ` / ${assessment.gpa_scale}`}
                    </p>
                </div>
                </div>

                {assessment.minimum_grade && (
                <p className="mt-3 text-sm text-gray-600">
                    Qualifying grade:{" "}
                    <strong>
                    {assessment.minimum_grade} or better
                    </strong>
                </p>
                )}

                <div className="mt-4 rounded-lg bg-white p-3">
                <p className="text-xs font-semibold text-gray-700">
                    Your academic assessment
                </p>

                <p className="mt-1 text-sm leading-6 text-gray-600">
                    {assessment.reason}
                </p>
                </div>

                {assessment.sources.map((source) => (
                <div key={source.id} className="mt-3">
                    <a
                    href={source.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-2 text-sm font-medium text-emerald-700 hover:underline"
                    >
                    <ExternalLink
                        size={15}
                        className="shrink-0"
                    />

                    {source.title}
                    </a>

                    {source.evidence_text && (
                    <details className="mt-3">
                        <summary className="cursor-pointer text-xs font-medium text-gray-500">
                        View supporting evidence
                        </summary>

                        <blockquote className="mt-3 border-l-2 border-emerald-200 pl-3 text-xs leading-6 text-gray-600">
                        {source.evidence_text}
                        </blockquote>

                        <p className="mt-2 text-xs text-gray-400">
                        Verified: {source.verified_date}
                        </p>
                    </details>
                    )}
                </div>
                ))}
            </div>
            )
        )}
        </div>
    </section>
    )}

      {/* Academic explanation */}
      <section className="border-b border-gray-100 p-6">
        <div className="rounded-xl bg-[#EEF5F1] p-5">
          <div className="flex items-center gap-2 text-[#123D35]">
            <Sparkles size={19} />

            <h3 className="font-semibold">
                {!isDiscovered &&
                recommendation.ai_generated &&
                recommendation.ai_verified
                    ? "AI insights"
                    : "Academic insights"}
            </h3>
          </div>

          <p className="mt-3 whitespace-pre-line text-sm leading-6 text-gray-700">
            {!isDiscovered &&
            recommendation.ai_verified &&
            aiExplanation
              ? aiExplanation
              : recommendation.explanation}
          </p>

          {recommendation.ai_verified && (
            <p className="mt-3 text-xs text-emerald-700">
              AI evaluation status checked against
              academic matching results.
            </p>
          )}
        </div>
      </section>

        {/* Financial aid */}
        {recommendation.financial_aid ? (
        <FinancialAidSection
            financialAid={recommendation.financial_aid}
            isDiscovered={isDiscovered}
        />
        ) : (
        <section className="border-b border-gray-100 p-6">
            <h3 className="font-semibold text-[#123D35]">
            Financial aid and affordability
            </h3>

            <div className="mt-4 rounded-xl bg-gray-50 p-4">
            <p className="text-sm leading-6 text-gray-600">
                Financial information is currently unavailable
                for this university. Tuition affordability
                and scholarship eligibility could not be assessed.
                Please consult the university's official website
                for current information.
            </p>
            </div>
        </section>
        )}

      {/* Disclaimer */}
      <div className="p-6">
        <p className="text-xs leading-5 text-gray-500">
          {recommendation.disclaimer}
        </p>
      </div>
    </article>
  );
}