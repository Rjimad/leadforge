import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { discoveryApi, auditApi, qualificationApi, outreachApi } from '@/services/api'
import {
  Store,
  Globe,
  Mail,
  Phone,
  MapPin,
  Calendar,
  TrendingUp,
  Send,
  ArrowLeft,
  ExternalLink,
} from 'lucide-react'
import type { Outreach } from '@/types'

export default function LeadDetails() {
  const { id } = useParams<{ id: string }>()

  const { data: lead, isLoading: leadLoading } = useQuery({
    queryKey: ['lead', id],
    queryFn: async () => {
      const response = await discoveryApi.getLead(id!)
      return response.data
    },
    enabled: !!id,
  })

  const { data: audit } = useQuery({
    queryKey: ['audit', id],
    queryFn: async () => {
      const response = await auditApi.getAudit(id!)
      return response.data
    },
    enabled: !!id,
  })

  const { data: qualification } = useQuery({
    queryKey: ['qualification', id],
    queryFn: async () => {
      const response = await qualificationApi.getQualification(id!)
      return response.data
    },
    enabled: !!id,
  })

  const { data: outreach } = useQuery({
    queryKey: ['outreach', id],
    queryFn: async () => {
      const response = await outreachApi.getOutreach(id!)
      return response.data
    },
    enabled: !!id,
  })

  if (leadLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
      </div>
    )
  }

  if (!lead) {
    return (
      <div className="flex flex-col items-center justify-center h-96">
        <p className="text-muted-foreground">Lead not found</p>
        <Link to="/leads">
          <Button variant="link" className="mt-2">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Lead Queue
          </Button>
        </Link>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="flex items-center space-x-4">
          <Link to="/leads">
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-4 w-4" />
            </Button>
          </Link>
          <div>
            <h1 className="text-3xl font-bold tracking-tight">
              {lead.store_name || lead.domain}
            </h1>
            <p className="text-muted-foreground">{lead.domain}</p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <Button variant="outline" asChild>
            <a href={`https://${lead.domain}`} target="_blank" rel="noopener noreferrer">
              <ExternalLink className="mr-2 h-4 w-4" />
              Visit Store
            </a>
          </Button>
          <Button>
            <Send className="mr-2 h-4 w-4" />
            Generate Outreach
          </Button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Priority Score</CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {lead.priority_score?.toFixed(1) || 'N/A'}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Status</CardTitle>
            <Store className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <Badge variant={lead.qualification_score ? 'default' : 'secondary'}>
              {lead.qualification_score ? 'Qualified' : 'Unqualified'}
            </Badge>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Platform</CardTitle>
            <Globe className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {lead.shopify_detected ? 'Shopify' : 'Other'}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Discovered</CardTitle>
            <Calendar className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {new Date(lead.discovered_at).toLocaleDateString()}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Tabs */}
      <Tabs defaultValue="overview" className="space-y-4">
        <TabsList>
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="audit">Audit</TabsTrigger>
          <TabsTrigger value="qualification">Qualification</TabsTrigger>
          <TabsTrigger value="outreach">Outreach</TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Store Information</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <div className="flex items-center space-x-2">
                  <Globe className="h-4 w-4 text-muted-foreground" />
                  <span>{lead.domain}</span>
                </div>
                {lead.email && (
                  <div className="flex items-center space-x-2">
                    <Mail className="h-4 w-4 text-muted-foreground" />
                    <span>{lead.email}</span>
                  </div>
                )}
                {lead.phone && (
                  <div className="flex items-center space-x-2">
                    <Phone className="h-4 w-4 text-muted-foreground" />
                    <span>{lead.phone}</span>
                  </div>
                )}
                {lead.location && (
                  <div className="flex items-center space-x-2">
                    <MapPin className="h-4 w-4 text-muted-foreground" />
                    <span>{lead.location}</span>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="audit" className="space-y-4">
          {audit ? (
            <Card>
              <CardHeader>
                <CardTitle>Audit Results</CardTitle>
                <CardDescription>
                  Completed on {new Date(audit.created_at).toLocaleString()}
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid gap-4 md:grid-cols-3">
                  <div className="text-center">
                    <div className="text-2xl font-bold">{audit.issues_count || 0}</div>
                    <p className="text-sm text-muted-foreground">Issues Found</p>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold">{audit.score?.toFixed(1) || 'N/A'}</div>
                    <p className="text-sm text-muted-foreground">Overall Score</p>
                  </div>
                  <div className="text-center">
                    <div className="text-2xl font-bold">{audit.pages_analyzed || 0}</div>
                    <p className="text-sm text-muted-foreground">Pages Analyzed</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="pt-6">
                <p className="text-center text-muted-foreground">
                  No audit performed yet.
                </p>
                <Link to={`/audit/${id}`}>
                  <Button className="mt-4">Run Audit</Button>
                </Link>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="qualification" className="space-y-4">
          {qualification ? (
            <Card>
              <CardHeader>
                <CardTitle>Qualification Results</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid gap-4 md:grid-cols-2">
                  <div>
                    <p className="text-sm font-medium">Pain Score</p>
                    <p className="text-2xl font-bold">
                      {qualification.pain_score?.toFixed(1) || 'N/A'}
                    </p>
                  </div>
                  <div>
                    <p className="text-sm font-medium">Buying Signals</p>
                    <p className="text-2xl font-bold">
                      {qualification.buying_signals_count || 0}
                    </p>
                  </div>
                  <div>
                    <p className="text-sm font-medium">Priority</p>
                    <Badge variant={qualification.priority === 'high' ? 'default' : 'secondary'}>
                      {qualification.priority || 'medium'}
                    </Badge>
                  </div>
                  <div>
                    <p className="text-sm font-medium">Contact Readiness</p>
                    <p className="text-2xl font-bold">
                      {qualification.contact_readiness ? 'Ready' : 'Not Ready'}
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="pt-6">
                <p className="text-center text-muted-foreground">
                  No qualification performed yet.
                </p>
                <Link to={`/qualify/${id}`}>
                  <Button className="mt-4">Run Qualification</Button>
                </Link>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="outreach" className="space-y-4">
          {outreach ? (
            <Card>
              <CardHeader>
                <CardTitle>Outreach Messages</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {outreach.messages?.map((message: Outreach, index: number) => (
                    <div key={index} className="rounded-lg border p-4">
                      <div className="flex items-center justify-between mb-2">
                        <Badge variant="outline">{message.type}</Badge>
                        <span className="text-xs text-muted-foreground">
                          {new Date(message.generated_at).toLocaleString()}
                        </span>
                      </div>
                      <p className="text-sm font-medium">{message.subject}</p>
                      <p className="text-sm text-muted-foreground">{message.body}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          ) : (
            <Card>
              <CardContent className="pt-6">
                <p className="text-center text-muted-foreground">
                  No outreach generated yet.
                </p>
                <Link to={`/outreach/${id}`}>
                  <Button className="mt-4">Generate Outreach</Button>
                </Link>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>
    </div>
  )
}
