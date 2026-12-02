import { ArrowUpRight, Menu, X } from 'lucide-react'
import { useRef, useState } from 'react'

import githubMark from '../assets/mark-github.svg'

export default function Header({ page }: { page: 'solver' | 'syntax' }) {
  const [menuOpen, setMenuOpen] = useState(false)
  const menuButton = useRef<HTMLButtonElement>(null)
  const home = import.meta.env.BASE_URL

  return (
    <header
      className="border-b border-divider"
      onKeyDown={(event) => {
        if (event.key === 'Escape' && menuOpen) {
          setMenuOpen(false)
          menuButton.current?.focus()
        }
      }}
    >
      <div className="relative mx-auto flex h-14 max-w-6xl items-center gap-2 px-5 sm:gap-4 sm:px-8">
        <a
          href={home}
          aria-current={page === 'solver' ? 'page' : undefined}
          className="mr-auto inline-flex h-10 items-center gap-2.5 rounded-control text-base font-semibold tracking-tight hover:text-focus"
        >
          <span aria-hidden="true" className="-translate-y-0.5 font-mono text-[1.75rem] leading-none text-focus">⊨</span>
          CDCL Solver
        </a>

        <button
          ref={menuButton}
          type="button"
          aria-label={menuOpen ? 'Close navigation menu' : 'Open navigation menu'}
          aria-controls="main-navigation"
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen((open) => !open)}
          className="grid size-9 cursor-pointer place-items-center rounded-control text-muted hover:bg-surface hover:text-ink sm:hidden"
        >
          {menuOpen ? <X aria-hidden="true" size={20} /> : <Menu aria-hidden="true" size={20} />}
        </button>

        <nav
          id="main-navigation"
          aria-label="Main navigation"
          className={`${menuOpen ? 'block' : 'hidden'} absolute inset-x-0 top-full z-10 border-b border-divider bg-page px-5 py-3 sm:static sm:block sm:border-0 sm:bg-transparent sm:p-0`}
        >
          <a
            href={`${home}syntax/`}
            aria-current={page === 'syntax' ? 'page' : undefined}
            className="flex h-9 items-center rounded-control px-3 font-medium text-muted decoration-focus decoration-2 underline-offset-4 hover:bg-surface hover:text-ink hover:underline focus-visible:text-ink focus-visible:underline aria-[current=page]:bg-surface aria-[current=page]:text-ink aria-[current=page]:underline"
          >
            Syntax
          </a>
        </nav>

        <a
          className="inline-flex h-9 shrink-0 items-center gap-1.5 rounded-control px-2 text-muted hover:bg-surface hover:text-ink focus-visible:text-ink"
          href="https://github.com/fexh10/cdcl-solver"
          target="_blank"
          rel="noreferrer"
          aria-label="GitHub repository (opens in a new tab)"
          title="GitHub repository"
        >
          <span
            aria-hidden="true"
            className="size-5 bg-current mask-contain mask-center mask-no-repeat"
            style={{ maskImage: `url("${githubMark}")` }}
          />
          <ArrowUpRight aria-hidden="true" size={14} />
        </a>
      </div>
    </header>
  )
}
