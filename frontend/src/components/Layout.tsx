import { Outlet, Link, useLocation } from 'react-router-dom'
import { useAuth } from '@/features/auth/AuthProvider'
import { Button } from '@/components/ui'
import { LayoutDashboard, FileText, GitBranch, Code, LogOut, Menu, X, ChevronDown, User } from 'lucide-react'
import { cn } from '@/lib/utils'
import { useState, useRef, useEffect } from 'react'

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  { name: 'New Audit', href: '/audits/new', icon: FileText },
  { name: 'Developer', href: '/developer', icon: Code },
]

export function Layout() {
  const { user, signOut } = useAuth()
  const location = useLocation()
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [userMenuOpen, setUserMenuOpen] = useState(false)
  const userMenuRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (userMenuRef.current && !userMenuRef.current.contains(e.target as Node)) {
        setUserMenuOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  return (
    <div className="min-h-screen bg-warm-50">
      {sidebarOpen && (
        <div className="fixed inset-0 z-40 bg-black/50 lg:hidden" onClick={() => setSidebarOpen(false)} aria-hidden="true" />
      )}
      <aside className={cn('fixed inset-y-0 left-0 z-50 w-64 bg-surface border-r border-border transform transition-transform duration-200 lg:translate-x-0', sidebarOpen ? 'translate-x-0' : '-translate-x-full')} aria-label="Sidebar">
        <div className="flex h-16 items-center justify-between px-4 border-b border-border lg:justify-start">
          <Link to="/dashboard" className="flex items-center gap-2" aria-label="TruthMesh Home">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-forest-500"><LayoutDashboard className="h-5 w-5 text-white" /></div>
            <span className="font-semibold text-lg text-charcoal-500">TruthMesh</span>
          </Link>
          <button className="lg:hidden p-2 rounded-lg hover:bg-warm-100" onClick={() => setSidebarOpen(false)} aria-label="Close sidebar"><X className="h-5 w-5" /></button>
        </div>
        <nav className="p-4 space-y-1" aria-label="Main navigation">
          {navigation.map((item) => {
            const isActive = location.pathname === item.href || (item.href !== '/dashboard' && location.pathname.startsWith(item.href))
            return <Link key={item.name} to={item.href} className={cn('flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors', isActive ? 'bg-forest-500/10 text-forest-600' : 'text-gray-600 hover:bg-warm-100 hover:text-charcoal-500')} aria-current={isActive ? 'page' : undefined}><item.icon className="h-5 w-5 flex-shrink-0" aria-hidden="true" />{item.name}</Link>
          })}
        </nav>
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-border lg:static lg:border-0 lg:bg-transparent">
          <div className="flex items-center gap-3 px-3 py-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-forest-500/10"><User className="h-5 w-5 text-forest-600" /></div>
            <div className="flex-1 min-w-0"><p className="text-sm font-medium text-charcoal-500 truncate">{user?.email}</p><p className="text-xs text-gray-500 truncate">Verified User</p></div>
          </div>
        </div>
      </aside>
      <div className="lg:pl-64">
        <header className="sticky top-0 z-30 flex h-16 items-center justify-between px-4 bg-surface/80 backdrop-blur-sm border-b border-border lg:px-6">
          <button className="lg:hidden p-2 rounded-lg hover:bg-warm-100" onClick={() => setSidebarOpen(true)} aria-label="Open sidebar"><Menu className="h-6 w-6" /></button>
          <div className="flex-1 lg:flex lg:justify-end lg:items-center lg:gap-4">
            <div className="relative" ref={userMenuRef}>
              <button className="flex items-center gap-2 p-2 rounded-lg hover:bg-warm-100" onClick={() => setUserMenuOpen(!userMenuOpen)} aria-expanded={userMenuOpen} aria-haspopup="true">
                <div className="flex h-8 w-8 items-center justify-center rounded-full bg-forest-500/10"><User className="h-5 w-5 text-forest-600" /></div>
                <span className="hidden sm:block text-sm font-medium text-charcoal-500">{user?.email?.split('@')[0]}</span>
                <ChevronDown className="h-4 w-4 text-gray-500" />
              </button>
              {userMenuOpen && (
                <div className="absolute right-0 mt-2 w-48 rounded-xl border border-border bg-surface shadow-lg py-1 z-50">
                  <Link to="/developer" className="flex items-center gap-2 px-4 py-2 text-sm text-gray-600 hover:bg-warm-100" onClick={() => setUserMenuOpen(false)}><Code className="h-4 w-4" />Developer Console</Link>
                  <hr className="my-1 border-border" />
                  <button onClick={async () => { await signOut(); setUserMenuOpen(false) }} className="flex w-full items-center gap-2 px-4 py-2 text-sm text-error-600 hover:bg-warm-100"><LogOut className="h-4 w-4" />Sign out</button>
                </div>
              )}
            </div>
          </div>
        </header>
        <main className="p-4 lg:p-6" id="main-content" role="main"><Outlet /></main>
      </div>
    </div>
  )
}