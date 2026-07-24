import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { organizationsApi } from '@/services/api'
import { useAuth } from '@/contexts/AuthContext'
import {
  Building2,
  Plus,
  Users,
  Settings,
  Trash2,
  RefreshCw,
} from 'lucide-react'

export default function Organizations() {
  const { user } = useAuth()
  const queryClient = useQueryClient()
  const [newOrgName, setNewOrgName] = useState('')

  const { data: organizations, isLoading } = useQuery({
    queryKey: ['organizations'],
    queryFn: async () => {
      const response = await organizationsApi.getOrganizations()
      return response.data
    },
  })

  const createMutation = useMutation({
    mutationFn: (name: string) => organizationsApi.createOrganization({ name }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['organizations'] })
      setNewOrgName('')
    },
  })

  const handleCreate = () => {
    if (!newOrgName.trim()) return
    createMutation.mutate(newOrgName)
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Organizations</h1>
        <p className="text-muted-foreground">
          Manage your organizations and teams
        </p>
      </div>

      {/* Create Organization */}
      <Card>
        <CardHeader>
          <CardTitle>Create Organization</CardTitle>
          <CardDescription>
            Set up a new organization for your team
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <div className="flex-1">
              <Label htmlFor="org-name">Organization Name</Label>
              <Input
                id="org-name"
                placeholder="e.g., Acme Inc."
                value={newOrgName}
                onChange={(e) => setNewOrgName(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleCreate()}
              />
            </div>
            <div className="flex items-end">
              <Button
                onClick={handleCreate}
                disabled={createMutation.isPending || !newOrgName.trim()}
              >
                {createMutation.isPending ? (
                  <RefreshCw className="mr-2 h-4 w-4 animate-spin" />
                ) : (
                  <Plus className="mr-2 h-4 w-4" />
                )}
                Create
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Organizations List */}
      <Card>
        <CardHeader>
          <CardTitle>Your Organizations</CardTitle>
          <CardDescription>
            {organizations?.length || 0} organizations
          </CardDescription>
        </CardHeader>
        <CardContent>
          {organizations && organizations.length > 0 ? (
            <div className="space-y-4">
              {organizations.map((org: any) => (
                <div
                  key={org.id}
                  className="flex items-center justify-between rounded-lg border p-4"
                >
                  <div className="flex items-center space-x-4">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/10">
                      <Building2 className="h-5 w-5 text-primary" />
                    </div>
                    <div>
                      <p className="font-medium">{org.name}</p>
                      <p className="text-sm text-muted-foreground">
                        {org.members_count || 0} members
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Badge variant={org.role === 'owner' ? 'default' : 'secondary'}>
                      {org.role}
                    </Badge>
                    <Button variant="ghost" size="icon">
                      <Settings className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="py-8 text-center text-muted-foreground">
              No organizations yet. Create one above!
            </p>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
