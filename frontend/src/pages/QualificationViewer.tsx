import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { qualificationApi } from '@/services/api'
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
} from 'lucide-react'
import type { QualificationResponse, BuyingSignal, PainPoint } from '@/types'

export default function QualificationViewer() {
  const { storeId } = useParams<{ storeId: string }>()

  const { data: qualification, isLoading } = useQuery({
    queryKey: ['qualification', storeId],
    queryFn: async () => {
      const response = await qualificationApi.getByStoreId(storeId!)
      return response.data
    },
    enabled: !!storeId,
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
      </div>
    )
  }

  if (!qualification) {
    return (
      <div className="flex flex-col items-center justify-center h-96">
        <p className="text-muted-foreground">No qualification data found</p>
        <Link to={`/qualify/${storeId}`}>
          <Button className="mt-4">Run Qualification</Button>
        </Link>
      </div>
    )
  }

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'high':
        return 'bg-red-500'
      case 'medium':
        return 'bg-yellow-500'
      case 'low':
        return 'bg-green-500'
      default:
        return 'bg-gray-500'
    }
  }

  const priorityRank = qualification.priority?.rank || 'N/A'
  const painLevel = qualification.pain_score?.level || 'N/A'
  const painScoreValue = qualification.pain_score?.score ?? 'N/A'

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
            <h1 className="text-3xl font-bold tracking-tight">Qualification Results</h1>
            <p className="text-muted-foreground">
              Store ID: {storeId?.slice(0, 8)}
            </p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <Badge
            variant={priorityRank === 'high' ? 'default' : 'secondary'}
            className={`${getPriorityColor(priorityRank)} text-white`}
          >
            {priorityRank} priority
          </Badge>
        </div>
      </div>

      {/* Stats */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Pain Score</CardTitle>
            <AlertTriangle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {painScoreValue}
            </div>
            <p className="text-xs text-muted-foreground">Level: {painLevel}</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Buying Signals</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {qualification.buying_signals?.length || 0}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Contact Readiness</CardTitle>
            <Mail className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="flex items-center space-x-2">
              {qualification.contact_readiness?.is_ready ? (
                <CheckCircle className="h-5 w-5 text-green-500" />
              ) : (
                <AlertTriangle className="h-5 w-5 text-yellow-500" />
              )}
              <span className="text-lg font-bold">
                {qualification.contact_readiness?.is_ready ? 'Ready' : 'Not Ready'}
              </span>
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Qualified At</CardTitle>
            <Calendar className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-lg font-bold">
              {new Date(qualification.qualified_at).toLocaleDateString()}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Tabs */}
      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList>
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="pain-points">Pain Points</TabsTrigger>
          <TabsTrigger value="buying-signals">Buying Signals</TabsTrigger>
          <TabsTrigger value="outreach-context">Outreach Context</TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Qualification Summary</CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-muted-foreground">{qualification.summary}</p>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="pain-points" className="space-y-4">
          {qualification.pain_points && qualification.pain_points.length > 0 ? (
            <div className="space-y-4">
              {qualification.pain_points.map((pain: PainPoint, index: number) => (
                <Card key={index}>
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-base">{pain.title}</CardTitle>
                      <Badge variant="outline">{pain.severity}</Badge>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-muted-foreground">{pain.description}</p>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            <Card>
              <CardContent className="pt-6">
                <p className="text-center text-muted-foreground">No pain points identified.</p>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="buying-signals" className="space-y-4">
          {qualification.buying_signals && qualification.buying_signals.length > 0 ? (
            <div className="space-y-4">
              {qualification.buying_signals.map((signal: BuyingSignal, index: number) => (
                <Card key={index}>
                  <CardHeader>
                    <div className="flex items-center justify-between">
                      <CardTitle className="text-base">{signal.title}</CardTitle>
                      <Badge variant="outline">{signal.type}</Badge>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-muted-foreground">{signal.description}</p>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            <Card>
              <CardContent className="pt-6">
                <p className="text-center text-muted-foreground">No buying signals detected.</p>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="outreach-context" className="space-y-4">
          {qualification.outreach_context ? (
            <Card>
              <CardHeader>
                <CardTitle>Outreach Context</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div>
                    <p className="text-sm font-medium">Recommended Approach</p>
                    <p className="text-sm text-muted-foreground">
                      {qualification.outreach_context.approach}
                    </p>
                  </div>
                  <div>
                    <p className="text-sm font-medium">Key Talking Points</p>
                    <ul className="mt-2 list-inside list-disc text-sm text-muted-foreground">
                      {qualification.outreach_context.talking_points?.map(
                        (point: string, index: number) => (
                          <li key={index}>{point}</li>
                        )
                      )}
                    </ul>
                  </div>
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="pt-6">
                <p className="text-center text-muted-foreground">No outreach context available.</p>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>
    </div>
  )
}
