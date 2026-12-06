import { PanelLeft } from "lucide-react"
import { useEffect, useState } from "react"
import { createHashRouter, Outlet, RouterProvider, useLocation } from "react-router"
import { Button } from "@/components/ui/button"
import { Toaster } from "@/components/ui/sonner"
import { Sidebar } from "@/components/Sidebar"
import { ProgressProvider } from "@/lib/store"
import { useMedia } from "@/lib/theme"
import { Dashboard } from "@/pages/Dashboard"
import { CoursePage } from "@/pages/CoursePage"
import { ExercisePage } from "@/pages/ExercisePage"

function Layout() {
  // Wide screens: the sidebar sits inline and can be collapsed (remembered) for focus.
  // Narrow screens: it becomes a slide-over drawer that closes when you pick an exercise.
  const wide = useMedia("(min-width: 1024px)")
  const [pinned, setPinned] = useState(() => localStorage.getItem("sidebar") !== "closed")
  const [drawer, setDrawer] = useState(false)
  const { pathname } = useLocation()
  useEffect(() => setDrawer(false), [pathname])
  useEffect(() => localStorage.setItem("sidebar", pinned ? "open" : "closed"), [pinned])
  const inline = wide && pinned
  const toggle = () => (wide ? setPinned((p) => !p) : setDrawer((d) => !d))

  return (
    <div className="flex h-dvh overflow-hidden bg-background text-foreground">
      {inline && <Sidebar onToggle={toggle} />}
      {!wide && drawer && (
        <div className="fixed inset-0 z-40 flex">
          <Sidebar onToggle={toggle} className="shadow-xl" />
          <button aria-label="Close menu" className="flex-1 bg-black/40" onClick={() => setDrawer(false)} />
        </div>
      )}
      <div className="flex min-w-0 flex-1 flex-col">
        {!inline && (
          <div className="flex h-10 shrink-0 items-center gap-2 border-b px-2">
            <Button variant="ghost" size="icon-sm" onClick={toggle} aria-label="Show navigation">
              <PanelLeft />
            </Button>
            <span className="text-sm font-semibold tracking-tight">gym</span>
          </div>
        )}
        <main className="min-h-0 flex-1 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  )
}

// Hash routing: the Python server only serves static files, no SPA fallback needed.
const router = createHashRouter([
  {
    element: <Layout />,
    children: [
      { path: "/", element: <Dashboard /> },
      { path: "/ex/:track/:slug", element: <ExercisePage /> },
      { path: "/ex/:track/:course/:slug", element: <CoursePage /> }, // course sessions: math/18.01sc/session-1-...
    ],
  },
])

export default function App() {
  return (
    <ProgressProvider>
      <RouterProvider router={router} />
      <Toaster position="bottom-right" />
    </ProgressProvider>
  )
}
