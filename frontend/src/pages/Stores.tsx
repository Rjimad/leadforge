import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { storesApi } from '@/services/api'
import { Search, ExternalLink, FileText, TrendingUp, Store as StoreIcon } from 'lucide-react'
import { Link } from 'react-router-dom'
import type { Store } from '@/types'

export default function Stores() {
  const [search, setSearch] = useState('')

  const { data: stores, isLoading } = useQuery({
    queryKey: ['stores'],
    queryFn: async () => {
      const response = await storesApi.getAll()
      return response.data
    },
  })

  const filteredStores = stores?.data?.filter((store: Store) =>
    store.domain?.toLowerCase().includes(search.toLowerCase()) ||
    store.url?.toLowerCase().includes(search.toLowerCase())
  ) || []

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Stores</h1>
        <p className="text-muted-foreground">
          Manage your analyzed stores
        </p>
      </div>

      {/* Search */}
      <Card>
        <CardContent className="pt-6">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Search stores..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9"
            />
          </div>
        </CardContent>
      </Card>

      {/* Stores List */}
      <Card>
        <CardHeader>
          <CardTitle>All Stores ({filteredStores.length})</CardTitle>
          <CardDescription>
            {filteredStores.length} stores found
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center py-8">
              <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            </div>
          ) : filteredStores.length > 0 ? (
            <div className="space-y-4">
              {filteredStores.map((store: Store) => (
                <div
                  key={store.id}
                  className="flex items-center justify-between rounded-lg border p-4 transition-colors hover:bg-accent/50"
                >
                  <div className="flex items-center space-x-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10">
                      <StoreIcon className="h-5 w-5 text-primary" />
                    </div>
                    <div>
                      <p className="font-medium">{store.domain}</p>
                      <p className="text-sm text-muted-foreground">{store.platform}</p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                    <div className="text-right">
                      <p className="text-lg font-bold">
                        {store.overall_score?.toFixed(1) || 'N/A'}
                      </p>
                      <p className="text-xs text-muted-foreground">Score</p>
                    </div>
                    <Badge variant={store.crawl_status === 'completed' ? 'default' : 'secondary'}>
                      {store.crawl_status}
                    </Badge>
                    <div className="flex space-x-1">
                      <Button variant="ghost" size="icon" asChild>
                        <a href={`https://${store.domain}`} target="_blank" rel="noopener noreferrer">
                          <ExternalLink className="h-4 w-4" />
                        </a>
                      </Button>
                      <Button variant="ghost" size="icon" asChild>
                        <Link to={`/stores/${store.id}`}>
                          <FileText className="h-4 w-4" />
                        </Link>
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No stores found. Start a discovery or audit to add stores.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
