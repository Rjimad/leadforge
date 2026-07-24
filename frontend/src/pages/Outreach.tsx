import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { outreachApi } from '@/services/api'
import { Search, Mail, Eye } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function Outreach() {
  const [search, setSearch] = useState('')

  const { data: outreach, isLoading } = useQuery({
    queryKey: ['outreach'],
    queryFn: async () => {
      const response = await outreachApi.getByLeadId('')
      return response.data
    },
  })

  const filteredOutreach = outreach?.messages?.filter((msg: any) =>
    msg.subject?.toLowerCase().includes(search.toLowerCase()) ||
    msg.lead_id?.toLowerCase().includes(search.toLowerCase())
  ) || []

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Outreach</h1>
        <p className="text-muted-foreground">
          View and manage your outreach messages
        </p>
      </div>

      {/* Search */}
      <Card>
        <CardContent className="pt-6">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
            <Input
              placeholder="Search outreach..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="pl-9"
            />
          </div>
        </CardContent>
      </Card>

      {/* Outreach List */}
      <Card>
        <CardHeader>
          <CardTitle>All Outreach ({filteredOutreach.length})</CardTitle>
          <CardDescription>
            {filteredOutreach.length} messages found
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex items-center justify-center py-8">
              <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            </div>
          ) : filteredOutreach.length > 0 ? (
            <div className="space-y-4">
              {filteredOutreach.map((msg: any, index: number) => (
                <div
                  key={index}
                  className="flex items-center justify-between rounded-lg border p-4 transition-colors hover:bg-accent/50"
                >
                  <div className="flex items-center space-x-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10">
                      <Mail className="h-5 w-5 text-primary" />
                    </div>
                    <div>
                      <p className="font-medium">{msg.subject || 'No subject'}</p>
                      <p className="text-sm text-muted-foreground">
                        Lead: {msg.lead_id?.slice(0, 8)} • {msg.type}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-4">
                    <Badge variant={msg.status === 'sent' ? 'default' : 'secondary'}>
                      {msg.status || 'pending'}
                    </Badge>
                    <Button variant="ghost" size="icon" asChild>
                      <Link to={`/outreach/${msg.lead_id}`}>
                        <Eye className="h-4 w-4" />
                      </Link>
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No outreach messages found. Generate outreach for a lead to see it here.
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
