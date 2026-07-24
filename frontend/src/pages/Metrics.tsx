import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { metricsApi } from '@/services/api'
import {
  Store,
  Users,
  FileText,
  AlertTriangle,
  TrendingUp,
  Activity,
  ArrowUpRight,
  ArrowDownRight,
  RefreshCw,
} from 'lucide-react'

export default function Metrics() {
  const { data: metrics, isLoading, refetch } = useQuery({
    queryKey: ['metrics'],
    queryFn: async () => {
      const response = await metricsApi.getMetrics()
      return response.data
    },
    refetchInterval: 30000,
  })

  const stats = [
    {
      title: 'Total Stores',
      value: metrics?.total_stores || 0,
      change: '+12%',
      trend: 'up',
      icon: Store,
    },
    {
      title: 'Total Leads',
      value: metrics?.total_leads || 0,
      change: '+8%',
      trend: 'up',
      icon: Users,
    },
    {
      title: 'Reports Generated',
      value: metrics?.total_reports || 0,
      change: '+24%',
      trend: 'up',
      icon: FileText,
    },
    {
      title: 'Issues Found',
      value: metrics?.total_issues || 0,
      change: '-5%',
      trend: 'down',
      icon: AlertTriangle,
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Metrics</h1>
          <p className="text-muted-foreground">
            System performance and usage metrics
          </p>
        </div>
        <Button
          variant="outline"
          onClick={() => refetch()}
          disabled={isLoading}
        >
          {isLoading ? (
            <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
          ) : (
            <RefreshCw className="mr-2 h-4 w-4" />
          )}
          Refresh
        </Button>
      </div>

      {/* Stats Grid */}
      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => (
          <Card key={stat.title}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">{stat.title}</CardTitle>
              <stat.icon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{stat.value.toLocaleString()}</div>
              <p className="flex items-center text-xs text-muted-foreground">
                {stat.trend === 'up' ? (
                  <ArrowUpRight className="mr-1 h-3 w-3 text-green-500" />
                ) : (
                  <ArrowDownRight className="mr-1 h-3 w-3 text-red-500" />
                )}
                {stat.change} from last month
              </p>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Performance Metrics */}
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>API Performance</CardTitle>
            <CardDescription>Response times and throughput</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Avg Response Time</span>
                <span className="text-sm text-muted-foreground">
                  {metrics?.avg_response_time || 'N/A'}ms
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Requests/min</span>
                <span className="text-sm text-muted-foreground">
                  {metrics?.requests_per_minute || 'N/A'}
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Error Rate</span>
                <span className="text-sm text-muted-foreground">
                  {metrics?.error_rate || 'N/A'}%
                </span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>System Health</CardTitle>
            <CardDescription>Current system status</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <Activity className="h-4 w-4 text-green-500" />
                  <span className="text-sm font-medium">API Status</span>
                </div>
                <span className="text-sm text-green-500">Operational</span>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <TrendingUp className="h-4 w-4 text-green-500" />
                  <span className="text-sm font-medium">Discovery Engine</span>
                </div>
                <span className="text-sm text-green-500">Running</span>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <AlertTriangle className="h-4 w-4 text-yellow-500" />
                  <span className="text-sm font-medium">AI Service</span>
                </div>
                <span className="text-sm text-yellow-500">Limited</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
