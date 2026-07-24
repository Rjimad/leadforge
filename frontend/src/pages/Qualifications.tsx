import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { qualificationApi } from '@/services/api'
import { Search, TrendingUp, Eye } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function Qualifications() {
  const [search, setSearch] = useState('')

  const { data: qualifications, isLoading } = useQuery({
    queryKey: ['qualifications'],
    queryFn: async () => {
      const response = await qualificationApi.getByStoreId('')
      return response.data
    },
  })

  const filteredQualifications = qualifications?.filter((q: any) =>
    q.domain?.toLowerCase().includes(search.toLowerCase()) ||
    q.store_name?.toLowerCase().includes(search.toLowerCase())
  ) || []

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Qualifications</h1>
        <p className="text-muted-foreground">
          View and manage your lead qualifications
        </p>
      </div>

      {/* Search */}
      <Card>
        <CardContent className="pt-6">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Search qualifications..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9"
            />
          </div>
        </CardContent>
      </Card>

      {/* Qualifications List */}
      <Card>
        <CardHeader>
          <CardTitle>All Qualifications ({filteredQualifications.length})</CardTitle>
          <CardDescription>
            {filteredQualifications.length} qualifications found
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center py-8">
              <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            </div>
          ) : filteredQualifications.length > 0 ? (
            <div className="space-y-4">
              {filteredQualifications.map((q: any) => (
                <div
                  key={q.lead_id}
                  className="flex items-center justify-between rounded-lg border p-4 transition-colors hover:bg-accent/50"
                >
                  <div className="flex items-center space-x-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10">
                      <TrendingUp className="h-5 w-5 text-primary" />
                    </div>
                    <div>
                      <p className="font-medium">{q.store_name || q.domain}</p>
                      <p className="text-sm text-muted-foreground">{q.domain}</p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                    <div className="text-right">
                      <p className="text-lg font-bold">
                        {typeof q.qualification_score === 'object' 
                          ? q.qualification_score?.overall?.toFixed(1) || 'N/A'
                          : q.qualification_score?.toFixed(1) || 'N/A'}
                      </p>
                      <p className="text-xs text-muted-foreground">Score</p>
                    </div>
                    <Badge variant={q.priority === 'high' ? 'default' : 'secondary'}>
                      {typeof q.priority === 'object' ? q.priority?.rank || 'medium' : q.priority || 'medium'}
                    </Badge>
                    <Button variant="ghost" size="icon" asChild>
                      <Link to={`/qualification/${q.lead_id}`}>
                        <Eye className="h-4 w-4" />
                      </Link>
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No qualifications found. Run qualification on a store to see results here.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
