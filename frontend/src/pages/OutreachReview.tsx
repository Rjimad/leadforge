import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Input } from '@/components/ui/input'
import { outreachApi } from '@/services/api'
import {
  Mail,
  Send,
  RefreshCw,
  Search,
  Clock,
} from 'lucide-react'
import type { Outreach } from '@/types'

export default function OutreachReview() {
  const [selectedLead, setSelectedLead] = useState<string | null>(null)
  const queryClient = useQueryClient()

  const { data: outreach, isLoading } = useQuery({
    queryKey: ['outreach', selectedLead],
    queryFn: async () => {
      if (!selectedLead) return null
      const response = await outreachApi.getByLeadId(selectedLead)
      return response.data
    },
    enabled: !!selectedLead,
  })

  const updateMutation = useMutation({
    mutationFn: ({ leadId, data }: { leadId: string; data: { subject?: string; body?: string; status?: string } }) =>
      outreachApi.update(leadId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['outreach'] })
    },
  })

  const getStatusIcon = (_status: string) => {
    return <Clock className="h-4 w-4 text-gray-500" />
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Outreach Review</h1>
        <p className="text-muted-foreground">
          Review and manage your outreach messages
        </p>
      </div>

      {/* Lead Selector */}
      <Card>
        <CardHeader>
          <CardTitle>Select Lead</CardTitle>
          <CardDescription>Choose a lead to view their outreach messages</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <Input
              placeholder="Enter lead ID or search..."
              value={selectedLead || ''}
              onChange={(e) => setSelectedLead(e.target.value)}
              className="flex-1"
            />
            <Button onClick={() => setSelectedLead(selectedLead)}>
              <Search className="mr-2 h-4 w-4" />
              Load Outreach
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Outreach Messages */}
      {selectedLead && (
        <Card>
          <CardHeader>
            <CardTitle>Outreach Message</CardTitle>
            <CardDescription>
              Outreach for lead {selectedLead.slice(0, 8)}
            </CardDescription>
          </CardHeader>
          <CardContent>
            {isLoading ? (
              <div className="flex items-center justify-center py-8">
                <RefreshCw className="h-6 w-6 animate-spin text-muted-foreground" />
              </div>
            ) : outreach ? (
              <div className="rounded-lg border p-4">
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center space-x-2">
                    <Badge variant="outline">{outreach.type}</Badge>
                    <span className="text-sm text-muted-foreground">
                      Generated: {new Date(outreach.generated_at).toLocaleString()}
                    </span>
                  </div>
                </div>
                <div className="space-y-2">
                  <div>
                    <p className="text-sm font-medium">Subject:</p>
                    <p className="text-sm text-muted-foreground">{outreach.subject}</p>
                  </div>
                  <div>
                    <p className="text-sm font-medium">Body:</p>
                    <p className="text-sm text-muted-foreground whitespace-pre-wrap">
                      {outreach.body}
                    </p>
                  </div>
                </div>
              </div>
            ) : (
              <p className="py-8 text-center text-muted-foreground">
                No outreach message found for this lead.
              </p>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  )
}
