import { Link, NavLink, Outlet } from 'react-router-dom'
import { LogoMark } from '@/components/LogoMark'
import '@/desk/desk.css'

/** Light "desk" frame shared by the landing, comparison, ask and practice pages. */
export function DeskShell() {
  return (
    <div className="desk">
      <div className="desk-frame">
        <header className="desk-top">
          <Link to="/" className="desk-brand">
            <LogoMark className="desk-brand__mark" />
            FormCheck
          </Link>
          <nav aria-label="Main" className="desk-nav">
            <NavLink to="/" end>
              Overview
            </NavLink>
            <NavLink to="/compare">Compare</NavLink>
            <NavLink to="/ask" aria-label="Ask the coach">
              Ask<span className="desk-nav__more"> the coach</span>
            </NavLink>
            <NavLink to="/practice">Practice</NavLink>
          </nav>
        </header>
        <main>
          <Outlet />
        </main>
        <footer className="desk-foot">
          <p>
            Technique guidance only, not medical advice. Your video is deleted as soon as we’ve
            finished reading it; the results are temporary.
          </p>
          <Link to="/upload">Earlier single-clip prototype</Link>
        </footer>
      </div>
    </div>
  )
}
