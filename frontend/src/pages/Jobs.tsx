import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { discoveryApi, auditApi, reportsApi } from '@/services/api'
import {
  Search,
  RefreshCw,
  Square,
  Clock,
  CheckCircle,
  XCircle,
  AlertTriangle,
} from 'lucide-react'
import type { DiscoveryJob, AuditJob, ReportJob } from '@/types'

type Job = DiscoveryJob | AuditJob | ReportJob

export default function Jobs() {
  const [filter, setFilter] = useState<'all' | 'running' | 'completed' | 'failed'>('all')
  const [search, setSearch] = useState('')
  const queryClient = useQueryClient()

  const { data: discoveryJobs, isLoading: discoveryLoading } = useQuery({
    queryKey: ['discovery-jobs'],
    queryFn: async () => {
      const response = await discoveryApi.getJobs()
      return response.data
    },
  })

  const { data: auditJobs, isLoading: auditLoading } = useQuery({
    queryKey: ['audit-jobs'],
    queryFn: async () => {
      const response = await auditApi.getJobs()
      return response.data
    },
  })

  const { data: reportJobs, isLoading: reportLoading } = useQuery({
    queryKey: ['report-jobs'],
    queryFn: async () => {
      const response = await reportsApi.getJobs()
      return response.data
    },
  })

  const cancelMutation = useMutation({
    mutationFn: (jobId: string) => discoveryApi.cancelJob(jobId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['discovery-jobs'] })
      queryClient.invalidateQueries({ queryKey: ['audit-jobs'] })
      queryClient.invalidateQueries({ queryKey: ['report-jobs'] })
    },
  })

  const allJobs: Job[] = [
    ...(discoveryJobs || []).map((job: DiscoveryJob) => ({ ...job, type: 'discovery' })),
    ...(auditJobs || []).map((job: AuditJob) => ({ ...job, type: 'audit' })),
    ...(reportJobs || []).map((job: ReportJob) => ({ ...job, type: 'report' })),
  ].sort((a, b) => new Date(b.created_at).getTime() - new Date(a.created_at).getTime())

  const filteredJobs = allJobs.filter((job) => {
    if (filter !== 'all' && job.status !== filter) return false
    if (search && !job.job_id?.toLowerCase().includes(search.toLowerCase())) return false
    return true
  })

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-green-500" />
      case 'running':
        return <Clock className="h-4 w-4 text-blue-500 animate-pulse" />
      case 'queued':
        return <Clock className="h-4 w-4 text-yellow-500" />
      case 'failed':
        return <XCircle className="h-4 w-4 text-red-500" />
      case 'cancelled':
        return <Square className="h-4 w-4 text-gray-500" />
      default:
        return <AlertTriangle className="h-4 w-4 text-gray-500" />
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Jobs</h1>
        <p className="text-muted-foreground">
          Monitor and manage background jobs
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
                  placeholder="Search jobs..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="pl-9"
                />
              </div>
            </div>
            <div className="flex gap-2">
              {['all', 'running', 'completed', 'failed'].map((status) => (
                <Button
                  key={status}
                  variant={filter === status ? 'default' : 'outline'}
                  onClick={() => setFilter(status as typeof filter)}
                >
                  {status.charAt(0).toUpperCase() + status.slice(1)}
                </Button>
              ))}
            </div>
            <Button
              variant="outline"
              onClick={() => {
                queryClient.invalidateQueries({ queryKey: ['discovery-jobs'] })
                queryClient.invalidateQueries({ queryKey: ['audit-jobs'] })
                queryClient.invalidateQueries({ queryKey: ['report-jobs'] })
              }}
            >
              <RefreshCw className="mr-2 h-4 w-4" />
              Refresh
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Jobs List */}
      <Card>
        <CardHeader>
          <CardTitle>All Jobs ({filteredJobs.length})</CardTitle>
          <CardDescription>
            {filteredJobs.length} jobs found
          </CardDescription>
        </CardHeader>
        <CardContent>
          {(discoveryLoading || auditLoading || reportLoading) ? (
            <div className="flex items-center justify-center py-8">
              <RefreshCw className="h-6 w-6 animate-spin text-muted-foreground" />
            </div>
          ) : filteredJobs.length > 0 ? (
            <div className="space-y-4">
              {filteredJobs.map((job: Job) => (
                <div
                  key={job.job_id}
                  className="flex items-center justify-between rounded-lg border p-4"
                >
                  <div className="flex items-center space-x-4">
                    {getStatusIcon(job.status)}
                    <div>
                      <p className="font-medium">
                        {job.type === 'discovery' ? 'Discovery Job' : job.type === 'audit' ? 'Audit Job' : 'Report Job'}
                      </p>
                      <p className="text-sm text-muted-foreground">
                        {new Date(job.created_at).toLocaleString()}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Badge variant={job.status === 'completed' ? 'default' : 'secondary'}>
                      {job.status}
                    </Badge>
                    {(job.status === 'running' || job.status === 'queued') && (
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
              No jobs found.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
