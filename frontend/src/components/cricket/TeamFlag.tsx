import type { Team } from '../../types/cricket'

const countryCodes: Record<string, string> = {
  IND: 'in',
  AUS: 'au',
  ENG: 'gb-eng',
  NZ: 'nz',
  SA: 'za',
  PAK: 'pk',
  SL: 'lk',
  BAN: 'bd',
  AFG: 'af',
  WI: '',
}

export default function TeamFlag({ team }: { team: Team }) {
  const countryCode = countryCodes[team.shortName]

  const imageUrl =
    team.logoUrl ||
    (countryCode
      ? `https://flagcdn.com/w80/${countryCode}.png`
      : null)

  return (
    <div className="flex h-10 w-14 shrink-0 items-center justify-center overflow-hidden rounded border border-[var(--border)] bg-[var(--surface-secondary)]">
      {imageUrl ? (
        <img
          src={imageUrl}
          alt={`${team.name} flag`}
          className="h-full w-full object-cover"
        />
      ) : (
        <span className="text-xs font-bold">
          {team.shortName}
        </span>
      )}
    </div>
  )
}
