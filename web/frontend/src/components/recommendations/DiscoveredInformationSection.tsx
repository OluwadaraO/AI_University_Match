import {
  BookOpen,
  ExternalLink,
  Globe,
  ChevronDown,
  Info,
  Wallet,
  CheckCircle2,
  XCircle,
  CircleHelp,
} from "lucide-react";

import type {
  AssessmentStatus,
  DiscoveredSource,
  ProgramRecommendation,
} from "../../types/recommendation";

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
    minimum_credits: "Minimum academic credits",
    minimum_gpa: "Minimum GPA",
    minimum_percentage: "Minimum academic average",
    subject_requirement: "Subject requirement",
    other: "Additional requirement",
  };

  return labels[type] ?? type.replaceAll("_", " ");
}

function SourceDetails({
  source,
}: {
  source: DiscoveredSource;
}) {
  return (
    <div className="mt-3">
      <a
        href={source.url}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-flex items-center gap-2 text-sm font-medium text-emerald-700 hover:underline"
      >
        <ExternalLink size={15} className="shrink-0" />
        {source.title}
      </a>

      <details className="mt-3">
        <summary className="flex cursor-pointer list-none items-center gap-2 text-xs font-medium text-gray-500">
          View supporting evidence
          <ChevronDown size={14} />
        </summary>

        <blockquote className="mt-3 border-l-2 border-emerald-200 pl-3 text-xs leading-6 text-gray-600">
          {source.evidence_text}
        </blockquote>

        <p className="mt-2 text-xs text-gray-400">
          Retrieved: {source.retrieved_date}
        </p>
      </details>
    </div>
  );
}

export default function DiscoveredInformationSection({
  recommendation,
}: Props) {
    const requirements =
    recommendation.discovered_requirements ?? [];
    
    const assessedFinancialSources = new Set([
    recommendation.financial_aid?.tuition_source?.url,
    ...(recommendation.financial_aid?.scholarships ?? [])
        .map((scholarship) => scholarship.source.url),
    ]);

    const financialSources = (
    recommendation.discovered_financial_sources ?? []
    ).filter(
    (source) => !assessedFinancialSources.has(source.url)
    );

  const metCount = requirements.filter(
    (requirement) =>
      requirement.status === "SATISFIED"
  ).length;

  const unmetCount = requirements.filter(
    (requirement) =>
      requirement.status === "NOT_SATISFIED"
  ).length;

  const unknownCount = requirements.filter(
    (requirement) =>
      (requirement.status ?? "UNKNOWN") === "UNKNOWN"
  ).length;

  return (
    <>
      {/* Program discovery */}
      <section className="border-b border-gray-100 p-6">
        <div className="flex items-center gap-2 text-[#123D35]">
          <Globe size={20} />

          <h3 className="font-semibold">
            Program information
          </h3>
        </div>

        <p className="mt-3 text-sm leading-6 text-gray-600">
          This program was found through a live search
          of university websites.
        </p>

        {recommendation.matched_major && (
          <p className="mt-3 text-sm text-gray-600">
            Matches your intended major:{" "}
            <strong>
              {recommendation.matched_major}
            </strong>
          </p>
        )}

        {recommendation.program_source && (
          <SourceDetails
            source={recommendation.program_source}
          />
        )}
      </section>

      {/* Personalized academic assessments */}
      <section className="border-b border-gray-100 p-6">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2 text-[#123D35]">
            <BookOpen size={20} />

            <h3 className="font-semibold">
              Academic requirements
            </h3>
          </div>

          <span className="text-xs text-gray-500">
            {requirements.length} retrieved
          </span>
        </div>

        <AcademicAssessmentSummary
        metCount={metCount}
        unmetCount={unmetCount}
        unknownCount={unknownCount}
        />

        <div className="mt-4 flex items-start gap-2 rounded-xl bg-amber-50 p-4 text-sm leading-6 text-amber-800">
          <Info
            size={18}
            className="mt-1 shrink-0"
          />

          <p>
            These requirements were extracted from
            university sources using AI and assessed
            against your recorded WAEC results where
            possible. Unconfirmed or unsupported
            requirements are marked as unknown.
            Meeting all retrieved requirements does
            not guarantee admission.
          </p>
        </div>

        <div className="mt-4 space-y-3">
          {requirements.length === 0 ? (
            <p className="rounded-xl bg-gray-50 p-4 text-sm text-gray-500">
              Detailed admission information is not
              currently available.
            </p>
          ) : (
            requirements.map((requirement, index) => (
              <div
                key={`${requirement.source.url}-${index}`}
                className="rounded-xl border border-gray-100 bg-gray-50 p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h4 className="font-medium text-gray-800">
                    {requirement.subject ??
                      formatRequirement(
                        requirement.requirement_type
                      )}
                  </h4>

                  <StatusBadge
                    status={
                      requirement.status ?? "UNKNOWN"
                    }
                  />
                </div>

                <span className="mt-2 block text-xs font-medium text-gray-500">
                  {requirement.scope === "program"
                    ? "Program-specific information"
                    : "University-wide information"}
                </span>

                <p className="mt-2 text-sm leading-6 text-gray-700">
                  {requirement.description}
                </p>

                {/* Subject grade comparison */}
                {requirement.requirement_type ===
                  "subject_requirement" &&
                  (requirement.student_grade != null ||
                    requirement.minimum_grade != null) && (
                    <div className="mt-4 grid grid-cols-2 gap-3">
                      <div className="rounded-lg border border-gray-100 bg-white p-3">
                        <p className="text-xs text-gray-500">
                          Your WAEC grade
                        </p>

                        <p className="mt-1 text-lg font-semibold text-[#123D35]">
                          {requirement.student_grade ??
                            "Not available"}
                        </p>
                      </div>

                      <div className="rounded-lg border border-gray-100 bg-white p-3">
                        <p className="text-xs text-gray-500">
                          Retrieved minimum grade
                        </p>

                        <p className="mt-1 text-lg font-semibold text-gray-800">
                          {requirement.minimum_grade ??
                            "Not specified"}
                        </p>
                      </div>
                    </div>
                  )}

                {/* Aggregate academic comparison */}
                {[
                  "minimum_credits",
                  "minimum_gpa",
                  "minimum_percentage",
                ].includes(requirement.requirement_type) && (
                  <div className="mt-4 grid grid-cols-2 gap-3">
                    <div className="rounded-lg border border-gray-100 bg-white p-3">
                      <p className="text-xs text-gray-500">
                        Your recorded value
                      </p>

                      <p className="mt-1 text-lg font-semibold text-[#123D35]">
                        {requirement.student_value ??
                          "Not available"}

                        {requirement.student_value != null &&
                          requirement.requirement_type ===
                            "minimum_percentage" &&
                          "%"}
                      </p>
                    </div>

                    <div className="rounded-lg border border-gray-100 bg-white p-3">
                      <p className="text-xs text-gray-500">
                        Retrieved minimum
                      </p>

                      <p className="mt-1 text-lg font-semibold text-gray-800">
                        {requirement.required_value ??
                          "Not specified"}

                        {requirement.required_value != null &&
                          requirement.requirement_type ===
                            "minimum_percentage" &&
                          "%"}
                      </p>
                    </div>
                  </div>
                )}

                {requirement.requirement_type ===
                  "minimum_credits" &&
                  requirement.minimum_grade && (
                    <p className="mt-3 text-sm text-gray-600">
                      Retrieved qualifying grade:{" "}
                      <strong>
                        {requirement.minimum_grade}
                      </strong>{" "}
                      or better
                    </p>
                  )}

                {/* Coursework duration */}
                {requirement.requirement_type ===
                  "subject_requirement" &&
                  requirement.required_value != null && (
                    <p className="mt-3 text-sm text-gray-600">
                      Retrieved coursework requirement:{" "}
                      <strong>
                        {requirement.required_value} years
                      </strong>
                    </p>
                  )}

                {/* Personalized assessment explanation */}
                <div className="mt-4 rounded-lg bg-white p-3">
                  <p className="text-xs font-semibold text-gray-700">
                    Your academic assessment
                  </p>

                  <p className="mt-1 text-sm leading-6 text-gray-600">
                    {requirement.reason ||
                      "This requirement has not yet been evaluated."}
                  </p>
                </div>

                <SourceDetails
                  source={requirement.source}
                />
              </div>
            ))
          )}
        </div>
      </section>

      {/* Financial sources */}
      {financialSources.length > 0 && (
      <section className="border-b border-gray-100 p-6">
        <div className="flex items-center gap-2 text-[#123D35]">
          <Wallet size={20} />

          <h3 className="font-semibold">
            Additional financial sources
          </h3>
        </div>

        <p className="mt-3 text-sm leading-6 text-gray-500">
          Confirm tuition amounts, scholarship
          availability and international student
          eligibility directly with the university.
        </p>

        {financialSources.length === 0 ? (
          <p className="mt-4 rounded-xl bg-gray-50 p-4 text-sm text-gray-500">
            Financial information could not be
            established from the available sources.
          </p>
        ) : (
          <div className="mt-4 space-y-3">
            {financialSources.map((source, index) => (
              <div
                key={`${source.url}-${index}`}
                className="rounded-xl border border-gray-100 p-4"
              >
                <SourceDetails source={source} />
              </div>
            ))}
          </div>
        )}
      </section>
      )}
    </>
  );
}