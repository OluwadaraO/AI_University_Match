import {
  Wallet,
  Award,
  ExternalLink,
  CircleHelp,
  AlertCircle,
  CheckCircle2,
  Sparkles,
  ChevronDown,
} from "lucide-react";

import type {
  FinancialAid,
  FinancialSource,
  ScholarshipAssessment,
} from "../../types/recommendation";

type Props = {
  financialAid: FinancialAid;
  isDiscovered?: boolean;
};

function formatMoney(
  amount: number | null,
  currency: string = "USD"
) {
  if (amount === null) {
    return "Not available";
  }

  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 0,
  }).format(amount);
}

const affordabilityConfig = {
  WITHIN_BUDGET: {
    label: "Within tuition budget",
    style: "bg-emerald-50 text-emerald-700",
    icon: CheckCircle2,
  },
  ABOVE_BUDGET: {
    label: "Above tuition budget",
    style: "bg-amber-50 text-amber-700",
    icon: AlertCircle,
  },
  UNKNOWN: {
    label: "Affordability unknown",
    style: "bg-gray-100 text-gray-600",
    icon: CircleHelp,
  },
};

const coverageLabels: Record<string, string> = {
  full_tuition: "Full tuition",
  full_cost: "Full cost of attendance",
  partial: "Partial funding",
  variable: "Variable award",
  unknown: "Coverage unknown",
};

const preferenceLabels: Record<string, string> = {
  full: "Full tuition funding",
  partial: "Partial scholarship",
  preferred: "Scholarships preferred",
  none: "No scholarship requested",
  unsure: "Not decided",
};

function FinancialMetric({
  label,
  value,
  warning = false,
}: {
  label: string;
  value: string;
  warning?: boolean;
}) {
  return (
    <div className="rounded-xl bg-gray-50 p-4">
      <p className="text-xs text-gray-500">
        {label}
      </p>

      <p
        className={`mt-2 text-lg font-semibold ${
          warning
            ? "text-amber-700"
            : "text-[#172B26]"
        }`}
      >
        {value}
      </p>
    </div>
  );
}

function FinancialSourceDetails({
  source,
  label,
}: {
  source: FinancialSource;
  label: string;
}) {
  return (
    <div className="mt-4">
      <a
        href={source.url}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-flex items-center gap-2 text-sm font-medium text-emerald-700 hover:underline"
      >
        <ExternalLink size={15} className="shrink-0" />
        {label}
      </a>

      <details className="mt-3">
        <summary className="flex cursor-pointer list-none items-center gap-2 text-xs font-medium text-gray-500">
          View supporting evidence
          <ChevronDown size={14} />
        </summary>

        <p className="mt-3 text-xs font-medium text-gray-600">
          {source.title}
        </p>

        <blockquote className="mt-2 border-l-2 border-emerald-200 pl-3 text-xs leading-6 text-gray-600">
          {source.evidence_text}
        </blockquote>

        {source.source_origin === "discovery" ? (
          <>
            {source.retrieved_date && (
              <p className="mt-2 text-xs text-gray-400">
                Retrieved: {source.retrieved_date}
              </p>
            )}

            <p className="mt-1 text-xs text-amber-700">
              AI-extracted information. Confirm details
              with the university.
            </p>
          </>
        ) : (
          source.verified_date && (
            <p className="mt-2 text-xs text-gray-400">
              Verified: {source.verified_date}
            </p>
          )
        )}
      </details>
    </div>
  );
}


function ScholarshipCard({
  scholarship,
}: {
  scholarship: ScholarshipAssessment;
}) {
  const deadlinePassed =
    scholarship.application_deadline !== null &&
    scholarship.application_deadline <
      new Date().toISOString().slice(0, 10);

  return (
    <div className="rounded-xl border border-gray-200 p-4">

      <div className="flex items-start gap-3">
        <div className="rounded-lg bg-[#EAF3EF] p-2 text-emerald-700">
          <Award size={20} />
        </div>

        <div className="flex-1">
          <h4 className="font-medium text-gray-800">
            {scholarship.name}
          </h4>

          <p className="mt-1 text-xs capitalize text-gray-500">
            {scholarship.scholarship_type} scholarship
          </p>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        <span className="rounded-full bg-gray-100 px-3 py-1 text-xs text-gray-600">
          {coverageLabels[scholarship.coverage_type] ??
            "Coverage unknown"}
        </span>

        {scholarship.international_eligible === true && (
          <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs text-emerald-700">
            International students considered
          </span>
        )}

        {scholarship.international_eligible === false && (
          <span className="rounded-full bg-red-50 px-3 py-1 text-xs text-red-700">
            International eligibility unconfirmed
          </span>
        )}

        {scholarship.international_eligible === null && (
          <span className="rounded-full bg-gray-100 px-3 py-1 text-xs text-gray-600">
                International eligibility unconfirmed
          </span>
        )}
      </div>

        <p className="mt-4 text-sm text-gray-600">
        Annual award:{" "}
        <strong>
            {scholarship.coverage_type === "variable"
            ? "Varies by award"
            : formatMoney(scholarship.annual_amount)}
        </strong>
        </p>

        {scholarship.coverage_type === "variable" && (
        <div className="mt-3 rounded-lg bg-gray-50 p-3">
            <p className="text-xs font-medium text-gray-700">
            Published scholarship information
            </p>

            <p className="mt-2 text-xs leading-5 text-gray-600">
            {scholarship.source.evidence_text}
            </p>

            <p className="mt-2 text-xs text-gray-500">
            The actual award amount has not been established
            for your profile.
            </p>
        </div>
        )}

      <p className="mt-2 text-sm text-gray-600">
        Individual eligibility:{" "}
        <strong>
          {scholarship.eligibility_status === "SATISFIED"
            ? "Recorded criteria met"
            : scholarship.eligibility_status ===
                "NOT_SATISFIED"
              ? "Recorded criteria not met"
              : "Not established"}
        </strong>
      </p>

      <p className="mt-2 text-sm text-gray-600">
        Funding preference:{" "}
        <strong>
          {scholarship.matches_preference === true
            ? "Matches"
            : scholarship.matches_preference === false
              ? "Does not match"
              : "Not established"}
        </strong>
      </p>

      {deadlinePassed && (
        <div className="mt-4 flex items-start gap-2 rounded-lg bg-amber-50 p-3 text-xs leading-5 text-amber-800">
          <AlertCircle
            size={16}
            className="mt-0.5 shrink-0"
          />

          The recorded deadline has passed. Future
          availability has not been confirmed.
        </div>
      )}

      <p className="mt-3 text-sm leading-6 text-gray-500">
        {scholarship.explanation}
      </p>

      <details className="mt-4 border-t border-gray-100 pt-3">
        <summary className="flex cursor-pointer list-none items-center justify-between text-sm font-medium text-[#123D35]">
          Eligibility and application details

          <ChevronDown size={16} />
        </summary>

        <div className="mt-3 space-y-3 text-sm leading-6 text-gray-600">
          <p>
            {scholarship.eligibility_requirements}
          </p>

          <p>
            Separate application:{" "}
            {scholarship.application_required === true
              ? "Required"
              : scholarship.application_required === false
                ? "Not required"
                : "Not specified"}
          </p>

          <p>
            Renewable:{" "}
            {scholarship.renewable === true
              ? "Yes, subject to requirements"
              : scholarship.renewable === false
                ? "No"
                : "Not specified"}
          </p>

          <p>
            Recorded deadline:{" "}
            {scholarship.application_deadline ??
              "Not specified"}
          </p>

          <p>
            Award cycle:{" "}
            {scholarship.source.academic_year ===
            "UNSPECIFIED"
              ? "Not specified"
              : scholarship.source.academic_year}
          </p>
        </div>
      </details>

      <FinancialSourceDetails
        source={scholarship.source}
        label="Official scholarship information"
        />
    </div>
  );
}

export default function FinancialAidSection({
  financialAid,
  isDiscovered = false,
}: Props) {
  const config =
    affordabilityConfig[
      financialAid.affordability_status
    ];

  const StatusIcon = config.icon;

  const hasPublishedTuition =
    financialAid.published_tuition != null;

  const hasConfirmedTuition =
    financialAid.annual_tuition != null;

  const showPublishedTuition =
    !hasConfirmedTuition && hasPublishedTuition;

  const publishedPeriodLabel =
    financialAid.published_tuition_period === "annual"
        ? "Per academic year"
        : financialAid.published_tuition_period === "semester"
        ? "Per semester"
        : "Billing period unconfirmed";

  const publishedApplicabilityLabel =
    financialAid.published_tuition_applicability ===
    "general_undergraduate"
        ? "General undergraduate rate"
        : financialAid.published_tuition_applicability ===
            "international"
        ? "Reported international rate"
        : financialAid.published_tuition_applicability ===
            "nonresident"
            ? "Reported nonresident rate"
            : "Applicant category unconfirmed";

  return (
    <section className="border-b border-gray-100 p-6">

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2 text-[#123D35]">
          <Wallet size={20} />

          <h3 className="font-semibold">
            Tuition and financial aid
          </h3>
        </div>

        <span
          className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-medium ${config.style}`}
        >
          <StatusIcon size={14} />
          {config.label}
        </span>
      </div>

      {financialAid.academic_year && (
        <p className="mt-2 text-xs text-gray-500">
          Academic year: {financialAid.academic_year}
        </p>
      )}


        {isDiscovered && (
        <div className="mt-4 flex items-start gap-2 rounded-xl bg-amber-50 p-4 text-sm leading-6 text-amber-800">
            <AlertCircle
            size={18}
            className="mt-1 shrink-0"
            />

            <p>
            Financial information was retrieved from
            university websites and assessed against your
            saved preferences. Confirm tuition amounts,
            scholarship availability and eligibility
            before applying.
            </p>
        </div>
        )}
      <div className="mt-5 grid grid-cols-2 gap-3">
        <FinancialMetric
        label={
            showPublishedTuition
            ? "Published tuition"
            : "Annual tuition"
        }
        value={formatMoney(
            showPublishedTuition
            ? financialAid.published_tuition
            : financialAid.annual_tuition,
            financialAid.currency
        )}
        />

        <FinancialMetric
          label="Your annual budget"
          value={
            financialAid.annual_budget === null
              ? "Not specified"
              : formatMoney(
                  financialAid.annual_budget,
                  financialAid.currency
                )
          }
        />

        <FinancialMetric
          label="Funding gap before aid"
          value={formatMoney(
            financialAid.funding_gap,
            financialAid.currency
          )}
          warning={
            financialAid.funding_gap !== null &&
            financialAid.funding_gap > 0
          }
        />

        <FinancialMetric
            label="Assessed scholarships"
            value={String(financialAid.scholarships.length)}
        />
        
      </div>
        {showPublishedTuition && (
        <div className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-4">
            <div className="flex items-center gap-2 text-sm font-semibold text-amber-800">
            <CircleHelp size={18} />

            Published tuition information
            </div>

            <div className="mt-3 space-y-1 text-sm text-amber-800">
            <p>
                Rate category: {publishedApplicabilityLabel}
            </p>

            <p>
                Billing period: {publishedPeriodLabel}
            </p>
            </div>

            <p className="mt-3 text-xs leading-5 text-amber-700">
            This amount was retrieved from the university's
            published tuition information. Its applicability
            to your student profile or annual billing basis
            has not been fully established. It is not used
            to calculate confirmed affordability.
            </p>
        </div>
        )}
      <p className="mt-3 text-xs leading-5 text-gray-500">
        Tuition does not include living expenses.
        Unconfirmed scholarships are not deducted
        from the funding gap.
      </p>

      {!hasConfirmedTuition && !hasPublishedTuition && (
        <div className="mt-4 flex items-start gap-2 rounded-lg bg-gray-50 p-3 text-sm leading-6 text-gray-600">
            <CircleHelp
            size={18}
            className="mt-1 shrink-0"
            />

            <p>
            Annual tuition could not be established from the
            available information for your applicant category
            and academic year. Affordability cannot be
            determined until the applicable tuition is known.
            </p>
        </div>
        )}

      {financialAid.tuition_source && (
        <FinancialSourceDetails
            source={financialAid.tuition_source}
            label="Official tuition information"
        />
        )}

      <div className="mt-6">
        <h4 className="font-semibold text-gray-800">
          Scholarship opportunities
        </h4>

        <p className="mt-2 text-sm text-gray-500">
          Your preference:{" "}
          {preferenceLabels[
            financialAid.scholarship_preference
          ] ?? "Not specified"}
        </p>

        <div className="mt-4 space-y-3">
            {financialAid.scholarships.length === 0 ? (
                <p className="rounded-xl bg-gray-50 p-4 text-sm text-gray-500">
                {isDiscovered
                    ? "No sufficiently supported scholarship opportunities were retrieved. This does not mean the university offers no scholarships."
                    : "No scholarship information is currently recorded for this university."}
                </p>
            ) : (
                financialAid.scholarships.map(
                (scholarship) => (
                    <ScholarshipCard
                    key={
                        scholarship.scholarship_id ??
                        `${scholarship.source.url}-${scholarship.name}`
                    }
                    scholarship={scholarship}
                    />
                )
                )
            )}
        </div>
      </div>

      <div className="mt-6 rounded-xl bg-[#EEF5F1] p-5">
        <div className="flex items-center gap-2 text-[#123D35]">
          <Sparkles size={18} />

          <h4 className="font-semibold">
            Financial insights
          </h4>
        </div>

        <p className="mt-3 text-sm leading-6 text-gray-700">
          {financialAid.explanation}
        </p>

        {financialAid.ai_generated &&
          financialAid.ai_assessment && (
            <details className="mt-4 border-t border-emerald-100 pt-3">
              <summary className="cursor-pointer text-sm font-medium text-emerald-800">
                View additional AI guidance
              </summary>

              <p className="mt-3 text-xs leading-5 text-gray-500">
                AI-generated guidance has not been
                independently verified. Confirm details
                using the official university sources.
              </p>

              <p className="mt-3 whitespace-pre-line text-sm leading-6 text-gray-700">
                {financialAid.ai_assessment.replace(
                  /\*\*/g,
                  ""
                )}
              </p>
            </details>
          )}
      </div>

      <p className="mt-4 text-xs leading-5 text-gray-400">
        {financialAid.disclaimer}
      </p>
    </section>
  );
}