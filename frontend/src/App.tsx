import React, { useMemo, useState } from 'react'
import MapView from './components/MapView'

export default function App() {
  const [when, setWhen] = useState(() => new Date())

  const iso = useMemo(() => {
    // Send ISO string with timezone offset
    return new Date(when).toISOString()
  }, [when])

  return (
    <div className="app">
      <div className="toolbar">
        <label>
          Date & time:
          <input
            type="datetime-local"
            value={toLocalDatetimeInputValue(when)}
            onChange={(e) => setWhen(fromLocalDatetimeInputValue(e.target.value))}
          />
        </label>
        <button onClick={() => setWhen(new Date())}>Now</button>
      </div>
      <div className="map-container">
        <MapView whenIso={iso} />
      </div>
    </div>
  )
}

function pad(n: number) { return n.toString().padStart(2, '0') }

function toLocalDatetimeInputValue(d: Date) {
  const yyyy = d.getFullYear()
  const mm = pad(d.getMonth() + 1)
  const dd = pad(d.getDate())
  const hh = pad(d.getHours())
  const mi = pad(d.getMinutes())
  return `${yyyy}-${mm}-${dd}T${hh}:${mi}`
}

function fromLocalDatetimeInputValue(v: string) {
  // Value is local time without timezone; construct Date in local TZ
  return new Date(v)
}
