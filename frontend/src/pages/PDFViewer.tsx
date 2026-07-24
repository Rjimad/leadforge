import { useParams, Link } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { reportsApi } from '@/services/api'
import {
  ArrowLeft,
  Download,
  Eye,
  FileText,
  Calendar,
  Clock,
  Share2,
  Printer,
  Maximize2,
  Minimize2,
} from 'lucide-react'
import type { Report } from '@/types'

export default function PDFViewer() {
  const { id } = useParams<{ id: string }>()

  const { data: report, isLoading } = useQuery({
    queryKey: ['report', id],
    queryFn: async () => {
      const response = await reportsApi.getById(id!)
      return response.data
    },
    enabled: !!id,
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
      </div>
    )
  }

  if (!report) {
    return (
      <div className="flex flex-col items-center justify-center h-96">
        <p className="text-muted-foreground">Report not found</p>
        <Link to="/reports">
          <Button variant="link" className="mt-2">
            <ArrowLeft className="mr-2 h-4 w-4" />
            Back to Reports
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
          <Link to={`/reports/${id}`}>
            <Button variant="ghost" size="icon">
              <ArrowLeft className="h-4 w-4" />
            </Button>
          </Link>
          <div>
            <h1 className="text-3xl font-bold tracking-tight">PDF Viewer</h1>
            <p className="text-muted-foreground">
              Report #{id?.slice(0, 8)} • {report.store_id}
            </p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <Button variant="outline" size="icon">
            <Maximize2 className="h-4 w-4" />
          </Button>
          <Button variant="outline" size="icon">
            <Minimize2 className="h-4 w-4" />
          </Button>
          <Button variant="outline" asChild>
            <a href={`/reports/${id}/download`} target="_blank" rel="noopener noreferrer">
              <Download className="mr-2 h-4 w-4" />
              Download
            </a>
          </Button>
        </div>
      </div>

      {/* PDF Viewer */}
      <Card className="min-h-[800px]">
        <CardContent className="p-0">
          <div className="flex h-[800px] items-center justify-center bg-muted/20">
            {report.format === 'pdf' ? (
              <div className="text-center">
                <FileText className="mx-auto h-16 w-16 text-muted-foreground" />
                <p className="mt-4 text-lg font-medium">PDF Report</p>
                <p className="text-sm text-muted-foreground">
                  Click download to view the full PDF
                </p>
                <Button className="mt-4" asChild>
                  <a href={`/reports/${id}/download`} target="_blank" rel="noopener noreferrer">
                    <Download className="mr-2 h-4 w-4" />
                    Open PDF
                  </a>
                </Button>
              </div>
            ) : (
              <div className="text-center">
                <FileText className="mx-auto h-16 w-16 text-muted-foreground" />
                <p className="mt-4 text-lg font-medium">Report Preview</p>
                <p className="text-sm text-muted-foreground">
                  This report is in {report.format.toUpperCase()} format
                </p>
                <div className="mt-6 max-w-2xl rounded-lg border bg-background p-6 text-left">
                  <pre className="whitespace-pre-wrap text-sm">
                    {typeof report.content === 'string' ? report.content : JSON.stringify(report.content, null, 2)}
                  </pre>
                </div>
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
