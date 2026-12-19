export default function Icon({ name, className = 'text-[20px]' }) {
  return (
    <span className={`material-symbols-outlined select-none shrink-0 ${className}`} aria-hidden="true">
      {name}
    </span>
  )
}
