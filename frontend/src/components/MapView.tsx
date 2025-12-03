import React, { useEffect, useMemo, useRef, useState } from 'react'
import mapboxgl from 'mapbox-gl'
import { useMeters } from '../hooks/useMeters'

mapboxgl.accessToken = import.meta.env.VITE_MAPBOX_TOKEN

export default function MapView({ whenIso }: { whenIso: string }) {
  const mapRef = useRef<mapboxgl.Map | null>(null)
  const containerRef = useRef<HTMLDivElement | null>(null)
  const [bbox, setBbox] = useState<string | null>(null)

  // Initialize map
  useEffect(() => {
    if (containerRef.current && !mapRef.current) {
      mapRef.current = new mapboxgl.Map({
        container: containerRef.current,
        style: 'mapbox://styles/mapbox/streets-v12',
        center: [-71.0589, 42.3601],
        zoom: 12.5,
      })

      mapRef.current.addControl(new mapboxgl.NavigationControl())

      mapRef.current.on('moveend', () => {
        const b = mapRef.current!.getBounds()
        setBbox(`${b.getWest()},${b.getSouth()},${b.getEast()},${b.getNorth()}`)
      })

      // set initial bbox
      const b = mapRef.current.getBounds()
      setBbox(`${b.getWest()},${b.getSouth()},${b.getEast()},${b.getNorth()}`)
    }
  }, [])

  const query = useMeters({ whenIso, bbox })

  // Add/update layer when data changes
  useEffect(() => {
    const map = mapRef.current
    if (!map) return

    const sourceId = 'meters'
    const layerId = 'meters-layer'

    const data = query.data ?? { type: 'FeatureCollection', features: [] }

    if (!map.getSource(sourceId)) {
      map.addSource(sourceId, { type: 'geojson', data, cluster: true, clusterRadius: 40 })
      map.addLayer({
        id: layerId,
        type: 'circle',
        source: sourceId,
        paint: {
          'circle-color': '#1db954',
          'circle-radius': [
            'interpolate', ['linear'], ['zoom'],
            10, 2,
            14, 4,
            16, 6,
          ],
          'circle-opacity': 0.7,
        },
      })
      // clusters
      map.addLayer({
        id: 'cluster-count',
        type: 'symbol',
        source: sourceId,
        filter: ['has', 'point_count'],
        layout: {
          'text-field': ['get', 'point_count_abbreviated'],
          'text-size': 12,
        },
        paint: {
          'text-color': '#0b5345'
        }
      })
    } else {
      const src = map.getSource(sourceId) as mapboxgl.GeoJSONSource
      src.setData(data as any)
    }
  }, [query.data])

  return <div id="map" ref={containerRef} />
}
