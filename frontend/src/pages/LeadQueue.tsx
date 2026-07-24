import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { discoveryApi } from '@/services/api'
import { Search, Filter, Star, ExternalLink, Mail, Store } from 'lucide-react'
import type { Lead } from '@/types'

export default function LeadQueue() {
  const [search, setSearch] = useState('')
  const [filter, setFilter] = useState<'all' | 'qualified' | 'unqualified'>('all')

  const { data: leads, isLoading } = useQuery({
    queryKey: ['leads', filter],
    queryFn: async () => {
      const response = await discoveryApi.getLeads()
      return response.data
    },
  })

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-500'
    if (score >= 60) return 'text-yellow-500'
    return 'text-red-500'
  }

  const getStatusBadge = (lead: Lead) => {
    if (lead.qualification_score) {
      return <Badge variant="default">Qualified</Badge>
    }
    return <Badge variant="secondary">Unqualified</Badge>
  }

  const filteredLeads = leads?.data?.filter((lead: Lead) =>
    lead.store_name?.toLowerCase().includes(search.toLowerCase()) ||
    lead.domain?.toLowerCase().includes(search.toLowerCase())
  ) || []

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Lead Queue</h1>
        <p className="text-muted-foreground">
          Manage and prioritize your discovered leads
        </p>
      </div>

      {/* Filters */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex gap-4">
            <div className="flex-1">
              <div className="relative">
                <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
                <Input
                  placeholder="Search leads..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="pl-9"
                />
              </div>
            </div>
            <div className="flex gap-2">
              <Button
                variant={filter === 'all' ? 'default' : 'outline'}
                onClick={() => setFilter('all')}
              >
                All
              </Button>
              <Button
                variant={filter === 'qualified' ? 'default' : 'outline'}
                onClick={() => setFilter('qualified')}
              >
                Qualified
              </Button>
              <Button
                variant={filter === 'unqualified' ? 'default' : 'outline'}
                onClick={() => setFilter('unqualified')}
              >
                Unqualified
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Leads Table */}
      <Card>
        <CardHeader>
          <CardTitle>Leads ({filteredLeads.length})</CardTitle>
          <CardDescription>
            {filteredLeads.length} leads found
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center py-8">
              <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            </div>
          ) : filteredLeads.length > 0 ? (
            <div className="space-y-4">
              {filteredLeads.map((lead: Lead) => (
                <div
                  key={lead.id}
                  className="flex items-center justify-between rounded-lg border p-4 transition-colors hover:bg-accent/50"
                >
                  <div className="flex items-center space-x-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10">
                      <Store className="h-5 w-5 text-primary" />
                    </div>
                    <div>
                      <p className="font-medium">{lead.store_name || lead.domain}</p>
                      <p className="text-sm text-muted-foreground">{lead.domain}</p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                    <div className="text-right">
                      <p className={`text-lg font-bold ${getScoreColor(lead.priority_score || 0)}`}>
                        {lead.priority_score?.toFixed(1) || 'N/A'}
                      </p>
                      <p className="text-xs text-muted-foreground">Priority Score</p>
                    </div>
                    {getStatusBadge(lead)}
                    <div className="flex space-x-1">
                      <Button variant="ghost" size="icon" asChild>
                        <a href={`https://${lead.domain}`} target="_blank" rel="noopener noreferrer">
                          <ExternalLink className="h-4 w-4" />
                        </a>
                      </Button>
                      <Button variant="ghost" size="icon" asChild>
                        <a href={`/leads/${lead.id}`}>
                          <Mail className="h-4 w-4" />
                        </a>
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No leads found. Start a discovery job to find leads.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
