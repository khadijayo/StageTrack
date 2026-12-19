export default function BrandLogo({ className = 'h-12 w-auto' }) {
  return (
    <img
      src="/logo-dz-stagetrack.png"
      alt="DZ-StageTrack — Stages, PFE, opportunités en Algérie"
      className={`object-contain ${className}`}
      decoding="async"
    />
  )
}
