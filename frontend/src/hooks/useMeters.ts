import { useQuery } from '@tanstack/react-query'

const API_BASE = import.meta.env.VITE_API_BASE || 'http://localhost:8000'

export function useMeters({ whenIso, bbox }: { whenIso: string, bbox: string | null }) {
  return useQuery({
    queryKey: ['meters', whenIso, bbox],
    enabled: Boolean(whenIso && bbox),
    queryFn: async () => {
      const url = new URL('/api/meters', API_BASE)
      url.searchParams.set('datetime', whenIso)
      url.searchParams.set('bbox', bbox!)
      const resp = await fetch(url.toString())
      if (!resp.ok) throw new Error(`API error: ${resp.status}`)
      return resp.json()
    },
    staleTime: 10_000,
  })
}
