import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { qualificationApi, outreachApi, reportsApi } from '@/services/api'
import {
  ArrowLeft,
  TrendingUp,
  Target,
  Mail,
  Phone,
  Calendar,
  DollarSign,
  AlertTriangle,
  CheckCircle,
  Clock,
  FileText,
  Send,
} from 'lucide-react'
import type { Qualification, Outreach, Report } from '@/types'

export default function OpportunityTimeline() {
  const { storeId } = useParams<{ storeId: string }>()

  const { data: qualification } = useQuery({
    queryKey: ['qualification', storeId],
    queryFn: async () => {
      const response = await qualificationApi.getByStoreId(storeId!)
      return response.data
    },
    enabled: !!storeId,
  })

  const { data: outreach } = useQuery({
    queryKey: ['outreach', storeId],
    queryFn: async () => {
      const response = await outreachApi.getByLeadId(storeId!)
      return response.data
    },
    enabled: !!storeId,
  })

  const { data: reports } = useQuery({
    queryKey: ['reports', storeId],
    queryFn: async () => {
      const response = await reportsApi.getByStore(storeId!)
      return response.data
    },
    enabled: !!storeId,
  })

  const timelineEvents = [
    ...(qualification ? [{ type: 'qualification', data: qualification, date: qualification.qualified_at }] : []),
    ...(outreach ? outreach.messages?.map((msg: Outreach) => ({ type: 'outreach', data: msg, date: msg.sent_at })) || [] : []),
    ...(reports ? reports.map((report: Report) => ({ type: 'report', data: report, date: report.created_at })) : []),
  ].sort((a, b) => new Date(b.date).getTime() - new Date(a.date).getTime())

  const getEventIcon = (type: string) => {
    switch (type) {
      case 'qualification':
        return <Target className="h-4 w-4" />
      case 'outreach':
        return <Mail className="h-4 w-4" />
      case 'report':
        return <FileText className="h-4 w-4" />
      default:
        return <Clock className="h-4 w-4" />
    }
  }

  const getEventColor = (type: string) => {
    switch (type) {
      case 'qualification':
        return 'bg-blue-500'
      case 'outreach':
        return 'bg-green-500'
      case 'report':
        return 'bg-purple-500'
      default:
        return 'bg-gray-500'
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="flex items-center space-x-4">
          <Link to={`/leads/${storeId}`}>
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-4 w-4" />
            </Button>
          </Link>
          <div>
            <h1 className="text-3xl font-bold tracking-tight">Opportunity Timeline</h1>
            <p className="text-muted-foreground">
              Track the progression of this lead through the pipeline
            </p>
          </div>
        </div>
      </div>

      {/* Stats */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Qualified</CardTitle>
            <CheckCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {qualification ? 'Yes' : 'No'}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Outreach Sent</CardTitle>
            <Send className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {outreach?.messages?.length || 0}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Reports</CardTitle>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {reports?.length || 0}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Priority</CardTitle>
            <Target className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold capitalize">
              {qualification?.priority || 'N/A'}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Timeline */}
      <Card>
        <CardHeader>
          <CardTitle>Activity Timeline</CardTitle>
          <CardDescription>
            All activities for this lead
          </CardDescription>
        </CardHeader>
        <CardContent>
          {timelineEvents.length > 0 ? (
            <div className="relative space-y-8">
              <div className="absolute left-4 top-0 bottom-0 w-px bg-border" />
              {timelineEvents.map((event, index) => (
                <div key={index} className="relative flex items-start space-x-4">
                  <div className={`relative z-10 flex h-8 w-8 items-center justify-center rounded-full ${getEventColor(event.type)} text-white`}>
                    {getEventIcon(event.type)}
                  </div>
                  <div className="flex-1 rounded-lg border p-4">
                    <div className="flex items-center justify-between">
                      <p className="font-medium capitalize">{event.type}</p>
                      <span className="text-sm text-muted-foreground">
                        {new Date(event.date).toLocaleString()}
                      </span>
                    </div>
                    <p className="mt-2 text-sm text-muted-foreground">
                      {event.type === 'qualification' && `Pain score: ${(event.data as Qualification).pain_score?.toFixed(1)}`}
                      {event.type === 'outreach' && `Channel: ${(event.data as Outreach).channel}`}
                      {event.type === 'report' && `Format: ${(event.data as Report).format}`}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No activity yet. Start by qualifying this lead.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
