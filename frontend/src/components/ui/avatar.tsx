import * as React from 'react'
import { cn } from '@/lib/utils'

interface AvatarProps {
  children: React.ReactNode
  className?: string
}

function Avatar({ children, className }: AvatarProps) {
  return (
    <div
      className={cn(
        'relative flex h-10 w-10 shrink-0 overflow-hidden rounded-full',
        className
      )}
    >
      {children}
    </div>
  )
}

interface AvatarFallbackProps {
  children: React.ReactNode
  className?: string
}

function AvatarFallback({ children, className }: AvatarFallbackProps) {
  return (
    <div
      className={cn(
        'flex h-full w-full items-center justify-center rounded-full bg-muted',
        className
      )}
    >
      {children}
    </div>
  )
}

interface AvatarImageProps {
  src?: string
  alt?: string
  className?: string
}

function AvatarImage({ src, alt, className }: AvatarImageProps) {
  return (
    <img
      src={src}
      alt={alt}
      className={cn('aspect-square h-full w-full', className)}
    />
  )
}

export { Avatar, AvatarFallback, AvatarImage }
