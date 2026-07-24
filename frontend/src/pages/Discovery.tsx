import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { discoveryApi } from '@/services/api'
import { Play, Square, RefreshCw } from 'lucide-react'
import type { DiscoveryJob, LeadSummary } from '@/types'

export default function Discovery() {
  const [query, setQuery] = useState('')
  const [maxResults, setMaxResults] = useState(50)
  const queryClient = useQueryClient()

  const { data: jobs, isLoading: jobsLoading } = useQuery({
    queryKey: ['discovery-jobs'],
    queryFn: async () => {
      const response = await discoveryApi.getJobs()
      return response.data
    },
  })

  const { data: results, isLoading: resultsLoading } = useQuery({
    queryKey: ['discovery-results'],
    queryFn: async () => {
      const response = await discoveryApi.getResults()
      return response.data
    },
  })

  const startMutation = useMutation({
    mutationFn: (params: { query: string; max_results: number }) =>
      discoveryApi.discover({ provider: 'bing_search', query: params.query, limit: params.max_results, apply_filters: true, apply_deduplication: true, score_leads: true }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['discovery-jobs'] })
      queryClient.invalidateQueries({ queryKey: ['discovery-results'] })
    },
  })

  const cancelMutation = useMutation({
    mutationFn: (jobId: string) => discoveryApi.cancelJob(jobId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['discovery-jobs'] })
    },
  })

  const handleStart = () => {
    if (!query.trim()) return
    startMutation.mutate({ query, max_results: maxResults })
    setQuery('')
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'bg-green-500'
      case 'running':
        return 'bg-blue-500'
      case 'queued':
        return 'bg-yellow-500'
      case 'failed':
        return 'bg-red-500'
      case 'cancelled':
        return 'bg-gray-500'
      default:
        return 'bg-gray-500'
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Discovery</h1>
        <p className="text-muted-foreground">
          Find new Shopify stores using AI-powered discovery
        </p>
      </div>

      {/* Start Discovery */}
      <Card>
        <CardHeader>
          <CardTitle>Start New Discovery</CardTitle>
          <CardDescription>
            Enter a search query to discover new Shopify stores
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <div className="flex-1">
              <Label htmlFor="query">Search Query</Label>
              <Input
                id="query"
                placeholder="e.g., fashion stores in New York"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleStart()}
              />
            </div>
            <div className="w-32">
              <Label htmlFor="max-results">Max Results</Label>
              <Input
                id="max-results"
                type="number"
                value={maxResults}
                onChange={(e) => setMaxResults(Number(e.target.value))}
              />
            </div>
            <div className="flex items-end">
              <Button
                onClick={handleStart}
                disabled={startMutation.isPending || !query.trim()}
              >
                {startMutation.isPending ? (
                  <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                ) : (
                  <Play className="mr-2 h-4 w-4" />
                )}
                Start Discovery
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Recent Jobs */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Jobs</CardTitle>
          <CardDescription>Your discovery job history</CardDescription>
        </CardHeader>
        <CardContent>
          {jobsLoading ? (
            <div className="flex items-center justify-center py-8">
              <RefreshCw className="h-6 w-6 animate-spin text-muted-foreground" />
            </div>
          ) : jobs && jobs.length > 0 ? (
            <div className="space-y-4">
              {jobs.map((job: DiscoveryJob) => (
                <div
                  key={job.job_id}
                  className="flex items-center justify-between rounded-lg border p-4"
                >
                  <div className="flex items-center space-x-4">
                    <div
                      className={`h-2 w-2 rounded-full ${getStatusColor(job.status)}`}
                    />
                    <div>
                      <p className="font-medium">Discovery Job</p>
                      <p className="text-sm text-muted-foreground">
                        {new Date(job.created_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Badge variant={job.status === 'completed' ? 'default' : 'secondary'}>
                      {job.status}
                    </Badge>
                    {job.status === 'running' && (
                      <Button
                        variant="ghost"
                        size="icon"
                        onClick={() => cancelMutation.mutate(job.job_id)}
                      >
                        <Square className="h-4 w-4" />
                      </Button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No discovery jobs yet. Start one above!
            </p>
          )}
        </CardContent>
      </Card>

      {/* Recent Results */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Results</CardTitle>
          <CardDescription>Latest discovered stores</CardDescription>
        </CardHeader>
        <CardContent>
          {resultsLoading ? (
            <div className="flex items-center justify-center py-8">
              <RefreshCw className="h-6 w-6 animate-spin text-muted-foreground" />
            </div>
          ) : results && results.length > 0 ? (
            <div className="space-y-4">
              {results.slice(0, 10).map((result: LeadSummary) => (
                <div
                  key={result.id}
                  className="flex items-center justify-between rounded-lg border p-4"
                >
                  <div>
                    <p className="font-medium">{result.store_name}</p>
                    <p className="text-sm text-muted-foreground">{result.domain}</p>
                  </div>
                  <div className="flex items-center space-x-2">
                    {result.shopify_detected && (
                      <Badge variant="default">Shopify</Badge>
                    )}
                    <Badge variant="secondary">
                      Score: {result.priority_score?.toFixed(1) || 'N/A'}
                    </Badge>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No results yet. Start a discovery job to see results here.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
