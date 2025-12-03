export type Position = [number, number]

export interface Feature {
  type: 'Feature'
  geometry: { type: 'Point', coordinates: Position }
  properties: Record<string, any>
}

export interface FeatureCollection {
  type: 'FeatureCollection'
  features: Feature[]
}
