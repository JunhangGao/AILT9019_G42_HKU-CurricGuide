/** Product identity: the tool states its own limits before it answers anything. */
const ScopeRibbon = () => (
  <div
    role="note"
    className="border-b border-[#DCD7CC] border-l-4 border-l-[#A3312A] bg-[#F4F1EA]"
  >
    <div className="mx-auto max-w-[1200px] px-6 py-2 text-[13px] leading-relaxed text-[#4A5468] md:px-10">
      <span className="label-caps mr-2 text-[#A3312A]">Informational only</span>
      This tool summarises a fixed set of HKU handbook sources. It is not academic advising and does not
      evaluate transcripts, approve enrolments, or replace your faculty office. Always verify requirements
      with the official handbook or HKU SIS.
    </div>
  </div>
);

export default ScopeRibbon;
