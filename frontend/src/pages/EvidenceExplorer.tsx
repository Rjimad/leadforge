import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { auditApi } from '@/services/api'
import {
  ArrowLeft,
  Download,
  Eye,
  FileText,
  Image,
  Link as LinkIcon,
} from 'lucide-react'
import type { Evidence } from '@/types'

export default function EvidenceExplorer() {
  const { id } = useParams<{ id: string }>()

  const { data: audit, isLoading: auditLoading } = useQuery({
    queryKey: ['audit', id],
    queryFn: async () => {
      const response = await auditApi.getById(id!)
      return response.data
    },
    enabled: !!id,
  })

  const { data: evidence, isLoading: evidenceLoading } = useQuery({
    queryKey: ['audit-evidence', id],
    queryFn: async () => {
      const response = await auditApi.getEvidence(id!)
      return response.data
    },
    enabled: !!id,
  })

  if (auditLoading || evidenceLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
      </div>
    )
  }

  if (!audit) {
    return (
      <div className="flex flex-col items-center justify-center h-96">
        <p className="text-muted-foreground">Audit not found</p>
        <Link to="/audits">
          <Button variant="link" className="mt-2">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Audits
          </Button>
        </Link>
      </div>
    )
  }

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'screenshot':
        return <Image className="h-4 w-4" />
      case 'text':
        return <FileText className="h-4 w-4" />
      case 'link':
        return <LinkIcon className="h-4 w-4" />
      default:
        return <FileText className="h-4 w-4" />
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="flex items-center space-x-4">
          <Link to={`/audit/${id}`}>
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-4 w-4" />
            </Button>
          </Link>
          <div>
            <h1 className="text-3xl font-bold tracking-tight">Evidence Explorer</h1>
            <p className="text-muted-foreground">
              Audit #{id?.slice(0, 8)} • Store: {audit.store_id}
            </p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <Button variant="outline">
            <Download className="mr-2 h-4 w-4" />
            Export All
          </Button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid gap-4 md:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Total Evidence</CardTitle>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{evidence?.length || 0}</div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Screenshots</CardTitle>
            <Image className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {evidence?.filter((e: Evidence) => e.type === 'screenshot').length || 0}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Text Evidence</CardTitle>
            <FileText className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {evidence?.filter((e: Evidence) => e.type === 'text').length || 0}
            </div>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Links</CardTitle>
            <LinkIcon className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">
              {evidence?.filter((e: Evidence) => e.type === 'link').length || 0}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Evidence Grid */}
      <Card>
        <CardHeader>
          <CardTitle>Evidence Items</CardTitle>
          <CardDescription>
            {evidence?.length || 0} items collected during audit
          </CardDescription>
        </CardHeader>
        <CardContent>
          {evidence && evidence.length > 0 ? (
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
              {evidence.map((item: Evidence) => (
                <Card key={item.id} className="transition-colors hover:bg-accent/50">
                  <CardHeader className="pb-2">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center space-x-2">
                        {getTypeIcon(item.type)}
                        <CardTitle className="text-sm">{item.title}</CardTitle>
                      </div>
                      <Badge variant="outline">{item.category}</Badge>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <p className="text-sm text-muted-foreground line-clamp-3">
                      {item.content}
                    </p>
                    {item.url && (
                      <a
                        href={item.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="mt-2 flex items-center text-sm text-primary hover:underline"
                      >
                        <Eye className="mr-1 h-3 w-3" />
                        View Source
                      </a>
                    )}
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No evidence collected for this audit.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
