/** The colours of the thin line of light around a cut-away panel. tokens.css refers to these. */
export function Edges() {
  return (
    <svg className="visually-hidden" aria-hidden="true">
      <defs>
        <linearGradient id="edge-frost" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#fff" />
          <stop offset="1" stopColor="#b9d5dc" />
        </linearGradient>
        <linearGradient id="edge-petrol" x1="0" y1="0" x2=".35" y2="1">
          <stop offset="0" stopColor="#7fc6d6" stopOpacity=".75" />
          <stop offset=".3" stopColor="#7fc6d6" stopOpacity=".18" />
          <stop offset=".8" stopColor="#7fc6d6" stopOpacity=".08" />
          <stop offset="1" stopColor="#7fc6d6" stopOpacity=".4" />
        </linearGradient>
        <linearGradient id="edge-glacier" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#fff" stopOpacity=".9" />
          <stop offset="1" stopColor="#fff" stopOpacity=".15" />
        </linearGradient>
      </defs>
    </svg>
  )
}
