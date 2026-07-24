import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { auditApi } from '@/services/api'
import { Search, AlertTriangle, Eye } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function Audits() {
  const [search, setSearch] = useState('')

  const { data: audits, isLoading } = useQuery({
    queryKey: ['audits'],
    queryFn: async () => {
      const response = await auditApi.getJobs()
      return response.data
    },
  })

  const filteredAudits = audits?.filter((audit: any) =>
    audit.store_id?.toLowerCase().includes(search.toLowerCase())
  ) || []

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Audits</h1>
        <p className="text-muted-foreground">
          View and manage your audit results
        </p>
      </div>

      {/* Search */}
      <Card>
        <CardContent className="pt-6">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Search audits..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9"
            />
          </div>
        </CardContent>
      </Card>

      {/* Audits List */}
      <Card>
        <CardHeader>
          <CardTitle>All Audits ({filteredAudits.length})</CardTitle>
          <CardDescription>
            {filteredAudits.length} audits found
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center py-8">
              <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            </div>
          ) : filteredAudits.length > 0 ? (
            <div className="space-y-4">
              {filteredAudits.map((audit: any) => (
                <div
                  key={audit.job_id}
                  className="flex items-center justify-between rounded-lg border p-4 transition-colors hover:bg-accent/50"
                >
                  <div className="flex items-center space-x-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10">
                      <AlertTriangle className="h-5 w-5 text-primary" />
                    </div>
                    <div>
                      <p className="font-medium">Audit #{audit.job_id?.slice(0, 8)}</p>
                      <p className="text-sm text-muted-foreground">
                        Store: {audit.store_id?.slice(0, 8)} • {new Date(audit.created_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                    <Badge variant={audit.status === 'completed' ? 'default' : 'secondary'}>
                      {audit.status}
                    </Badge>
                    <Button variant="ghost" size="icon" asChild>
                      <Link to={`/audit/${audit.store_id}`}>
                        <Eye className="h-4 w-4" />
                      </Link>
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No audits found. Start an audit to see results here.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
