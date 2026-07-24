import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { automationApi } from '@/services/api'
import {
  Play,
  Pause,
  Square,
  RefreshCw,
  Activity,
  Clock,
  CheckCircle,
  XCircle,
} from 'lucide-react'

export default function Automation() {
  const queryClient = useQueryClient()

  const { data: status, isLoading } = useQuery({
    queryKey: ['pipeline-status'],
    queryFn: async () => {
      const response = await automationApi.getStatus()
      return response.data
    },
    refetchInterval: 5000,
  })

  const runMutation = useMutation({
    mutationFn: (data: { lead_ids?: string[]; workflow_name?: string }) =>
      automationApi.runPipeline(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['pipeline-status'] })
    },
  })

  const pauseMutation = useMutation({
    mutationFn: () => automationApi.pausePipeline(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['pipeline-status'] })
    },
  })

  const resumeMutation = useMutation({
    mutationFn: () => automationApi.resumePipeline(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['pipeline-status'] })
    },
  })

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'running':
        return <Activity className="h-4 w-4 text-green-500 animate-pulse" />
      case 'paused':
        return <Pause className="h-4 w-4 text-yellow-500" />
      case 'completed':
        return <CheckCircle className="h-4 w-4 text-blue-500" />
      case 'failed':
        return <XCircle className="h-4 w-4 text-red-500" />
      default:
        return <Clock className="h-4 w-4 text-gray-500" />
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Automation Pipeline</h1>
        <p className="text-muted-foreground">
          Monitor and control your automation workflows
        </p>
      </div>

      {/* Pipeline Status */}
      <Card>
        <CardHeader>
          <CardTitle>Pipeline Status</CardTitle>
          <CardDescription>
            Current state of the automation pipeline
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center py-8">
              <RefreshCw className="h-6 w-6 animate-spin text-muted-foreground" />
            </div>
          ) : status ? (
            <div className="space-y-6">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-4">
                  {getStatusIcon(status.status)}
                  <div>
                    <p className="text-lg font-medium capitalize">{status.status}</p>
                    <p className="text-sm text-muted-foreground">
                      {status.current_step || 'Idle'}
                    </p>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  {status.status === 'running' ? (
                    <Button
                      variant="outline"
                      onClick={() => pauseMutation.mutate()}
                      disabled={pauseMutation.isPending}
                    >
                      {pauseMutation.isPending ? (
                        <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                      ) : (
                        <Pause className="mr-2 h-4 w-4" />
                      )}
                      Pause
                    </Button>
                  ) : status.status === 'paused' ? (
                    <Button
                      variant="outline"
                      onClick={() => resumeMutation.mutate()}
                      disabled={resumeMutation.isPending}
                    >
                      {resumeMutation.isPending ? (
                        <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                      ) : (
                        <Play className="mr-2 h-4 w-4" />
                      )}
                      Resume
                    </Button>
                  ) : (
                    <Button
                      onClick={() => runMutation.mutate({})}
                      disabled={runMutation.isPending}
                    >
                      {runMutation.isPending ? (
                        <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                      ) : (
                        <Play className="mr-2 h-4 w-4" />
                      )}
                      Run Pipeline
                    </Button>
                  )}
                </div>
              </div>

              {/* Progress */}
              {status.progress !== undefined && (
                <div className="space-y-2">
                  <div className="flex items-center justify-between text-sm">
                    <span>Progress</span>
                    <span>{status.progress}%</span>
                  </div>
                  <div className="h-2 w-full rounded-full bg-muted">
                    <div
                      className="h-2 rounded-full bg-primary transition-all"
                      style={{ width: `${status.progress}%` }}
                    />
                  </div>
                </div>
              )}

              {/* Stats */}
              <div className="grid gap-4 md:grid-cols-3">
                <div className="text-center">
                  <div className="text-2xl font-bold">{status.processed || 0}</div>
                  <p className="text-sm text-muted-foreground">Processed</p>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold">{status.failed || 0}</div>
                  <p className="text-sm text-muted-foreground">Failed</p>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold">{status.remaining || 0}</div>
                  <p className="text-sm text-muted-foreground">Remaining</p>
                </div>
              </div>
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No pipeline status available.
            </p>
          )}
        </CardContent>
      </Card>

      {/* Recent Runs */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Runs</CardTitle>
          <CardDescription>History of pipeline executions</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="flex items-center justify-between rounded-lg border p-4">
                <div className="flex items-center space-x-4">
                  <CheckCircle className="h-5 w-5 text-green-500" />
                  <div>
                    <p className="font-medium">Pipeline Run #{i}</p>
                    <p className="text-sm text-muted-foreground">
                      Completed {i * 2} hours ago
                    </p>
                  </div>
                </div>
                <Badge variant="default">Completed</Badge>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
