type Props = {
  metCount: number;
  unmetCount: number;
  unknownCount: number;
};

export default function AcademicAssessmentSummary({
  metCount,
  unmetCount,
  unknownCount,
}: Props) {
  return (
    <div className="mt-4 grid grid-cols-3 gap-3">
      <div className="rounded-xl bg-emerald-50 p-3 text-center">
        <p className="text-xl font-semibold text-emerald-700">
          {metCount}
        </p>

        <p className="mt-1 text-xs text-emerald-700">
          Met
        </p>
      </div>

      <div className="rounded-xl bg-red-50 p-3 text-center">
        <p className="text-xl font-semibold text-red-700">
          {unmetCount}
        </p>

        <p className="mt-1 text-xs text-red-700">
          Not met
        </p>
      </div>

      <div className="rounded-xl bg-amber-50 p-3 text-center">
        <p className="text-xl font-semibold text-amber-700">
          {unknownCount}
        </p>

        <p className="mt-1 text-xs text-amber-700">
          Unknown
        </p>
      </div>
    </div>
  );
}