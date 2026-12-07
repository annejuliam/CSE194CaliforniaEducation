/**
 * Shared map settings for the Explore Map.
 */

/** Default view: California. Leaflet uses `[lat, lng]`. */
export const MAP_CENTER = [37.2, -119.5]

export const ZOOM = {
  min: 5,
  max: 18,
  default: 6,
  city: 11,
  school: 14,
}

/** Labels for optional A/B comparison pins. */
export const MARKER_LABELS = ['A', 'B']
export const MARKER_COLORS = { A: '#1f2a37', B: '#7a3e9d' }

export const PLACE_TYPE_LABELS = { city: 'Cities', school: 'Schools' }

export const SCHOOLS_DATA_URL = `${import.meta.env.BASE_URL}data/schools.json`

export const OSM_TILE_URL = 'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png'
export const OSM_ATTRIBUTION =
  '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'

/**
 * FRPM → fill color.
 * Low FRPM (fewer meal-eligible students) ≈ higher-SES communities → blue.
 * High FRPM ≈ lower-SES communities → orange/red.
 */
export const FRPM_COLOR_STOPS = [
  { upTo: 0.25, color: '#2166ac', label: 'Under 25%' },
  { upTo: 0.4, color: '#67a9cf', label: '25–40%' },
  { upTo: 0.55, color: '#f7f7f7', label: '40–55%' },
  { upTo: 0.7, color: '#ef8a62', label: '55–70%' },
  { upTo: Infinity, color: '#b2182b', label: '70%+' },
]

/**
 * Dashboard Distance from Standard → fill color.
 * Negative (below Standard Met) → orange/red; positive (above) → blue.
 */
export const DFS_COLOR_STOPS = [
  { upTo: -70, color: '#b2182b', label: '70+ below' },
  { upTo: -20, color: '#ef8a62', label: '20–70 below' },
  { upTo: 20, color: '#f7f7f7', label: 'Near standard' },
  { upTo: 70, color: '#67a9cf', label: '20–70 above' },
  { upTo: Infinity, color: '#2166ac', label: '70+ above' },
]

/**
 * CAASPP % meeting/exceeding standards → fill color.
 * Low proficiency → orange/red; high proficiency → blue.
 */
export const PROFICIENCY_COLOR_STOPS = [
  { upTo: 0.25, color: '#b2182b', label: 'Under 25%' },
  { upTo: 0.4, color: '#ef8a62', label: '25–40%' },
  { upTo: 0.55, color: '#f7f7f7', label: '40–55%' },
  { upTo: 0.7, color: '#67a9cf', label: '55–70%' },
  { upTo: Infinity, color: '#2166ac', label: '70%+' },
]

export const COLOR_METRICS = [
  {
    id: 'frpm',
    label: 'FRPM eligibility',
    field: 'frpmEligibleShare',
    stops: FRPM_COLOR_STOPS,
    lowCaption: 'Lower need',
    highCaption: 'Higher need',
    note: 'Share of students eligible for free or reduced-price meals — not household income.',
  },
  {
    id: 'caasppEla',
    label: 'CAASPP ELA % met/exceeded',
    field: 'caasppElaMetExceededShare',
    stops: PROFICIENCY_COLOR_STOPS,
    lowCaption: 'Fewer proficient',
    highCaption: 'More proficient',
    note: 'Ed-Data share of students at levels 3–4 on the state English test (2025–26).',
  },
  {
    id: 'caasppMath',
    label: 'CAASPP Math % met/exceeded',
    field: 'caasppMathMetExceededShare',
    stops: PROFICIENCY_COLOR_STOPS,
    lowCaption: 'Fewer proficient',
    highCaption: 'More proficient',
    note: 'Ed-Data share of students at levels 3–4 on the state math test (2025–26).',
  },
  {
    id: 'ela',
    label: 'ELA Distance from Standard',
    field: 'elaDistanceFromStandard',
    stops: DFS_COLOR_STOPS,
    lowCaption: 'Below standard',
    highCaption: 'Above standard',
    note: '2025 Dashboard average points from “Standard Met” on the state English test.',
  },
  {
    id: 'math',
    label: 'Math Distance from Standard',
    field: 'mathDistanceFromStandard',
    stops: DFS_COLOR_STOPS,
    lowCaption: 'Below standard',
    highCaption: 'Above standard',
    note: '2025 Dashboard average points from “Standard Met” on the state math test.',
  },
]

export function colorForMetric(metric, value) {
  if (value === null || value === undefined || Number.isNaN(value)) return '#9aa0a6'
  const stop = metric.stops.find((s) => value < s.upTo) ?? metric.stops.at(-1)
  return stop.color
}

export function colorForFrpm(share) {
  return colorForMetric(COLOR_METRICS[0], share)
}
