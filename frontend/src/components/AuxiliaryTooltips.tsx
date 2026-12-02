import { useId, useLayoutEffect, useRef, useState, type ReactNode } from 'react'

import type { CNFEncoding } from '../api'
import { formulaToLatex, variableToLatex } from '../math'
import { parenthesizeBinaryFormula } from './Literals'
import MathExpression from './MathExpression'

function auxiliaryButton(target: EventTarget | null) {
  return target instanceof Element ? target.closest<HTMLButtonElement>('[data-auxiliary-id]') : null
}

export default function AuxiliaryTooltips({
  encoding,
  children,
}: { encoding: CNFEncoding | null | undefined; children: ReactNode }) {
  const [anchor, setAnchor] = useState<HTMLButtonElement | null>(null)
  const tooltip = useRef<HTMLDivElement>(null)
  const tooltipId = useId()
  const id = anchor?.dataset.auxiliaryId
  const definition = id === undefined ? undefined : encoding?.auxiliary_definitions[id]

  useLayoutEffect(() => {
    const bubble = tooltip.current
    if (!anchor || !bubble) return

    const position = () => {
      if (!anchor.isConnected) {
        setAnchor(null)
        return
      }

      const bounds = anchor.getBoundingClientRect()
      const { width, height } = bubble.getBoundingClientRect()
      const padding = 8
      const left = Math.max(padding, Math.min(bounds.left, document.documentElement.clientWidth - width - padding))
      const top = bounds.bottom + height <= window.innerHeight - padding
        ? bounds.bottom
        : Math.max(padding, bounds.top - height)
      bubble.style.left = `${left}px`
      bubble.style.top = `${top}px`
    }

    const dismissOutside = (event: PointerEvent) => {
      if (event.target instanceof Node && !anchor.contains(event.target) && !bubble.contains(event.target)) {
        setAnchor(null)
      }
    }

    function dismissOnEscape(event: KeyboardEvent) {
      if (event.key === 'Escape') setAnchor(null)
    }

    position()
    anchor.setAttribute('aria-describedby', tooltipId)
    window.addEventListener('scroll', position, { capture: true, passive: true })
    window.addEventListener('resize', position)
    document.addEventListener('pointerdown', dismissOutside)
    document.addEventListener('keydown', dismissOnEscape)
    return () => {
      anchor.removeAttribute('aria-describedby')
      window.removeEventListener('scroll', position, true)
      window.removeEventListener('resize', position)
      document.removeEventListener('pointerdown', dismissOutside)
      document.removeEventListener('keydown', dismissOnEscape)
    }
  }, [anchor, definition, tooltipId])

  if (!encoding) return children

  return (
    <div
      className="contents"
      onPointerOver={(event) => {
        const button = auxiliaryButton(event.target)
        if (button && event.pointerType !== 'touch') setAnchor(button)
      }}
      onPointerOut={(event) => {
        const button = auxiliaryButton(event.target)
        if (!button || event.pointerType === 'touch' || button === document.activeElement) return
        if (auxiliaryButton(event.relatedTarget) === button) return
        if (event.relatedTarget instanceof Node && tooltip.current?.contains(event.relatedTarget)) return
        setAnchor((current) => current === button ? null : current)
      }}
      onFocus={(event) => {
        const button = auxiliaryButton(event.target)
        if (button) setAnchor(button)
      }}
      onBlur={(event) => {
        const button = auxiliaryButton(event.target)
        if (button) setAnchor((current) => current === button ? null : current)
      }}
      onClick={(event) => {
        const button = auxiliaryButton(event.target)
        if (button) setAnchor(button)
      }}
    >
      {children}
      {id !== undefined && definition !== undefined && (
        <div
          id={tooltipId}
          ref={tooltip}
          role="tooltip"
          onPointerLeave={(event) => {
            if (anchor !== document.activeElement && auxiliaryButton(event.relatedTarget) !== anchor) setAnchor(null)
          }}
          className="fixed top-0 left-0 z-20 max-h-[50vh] w-max max-w-[min(22rem,calc(100vw_-_1rem))] overflow-auto rounded-control border border-divider bg-surface px-2.5 py-1.5 text-xs text-ink shadow-md"
        >
          <MathExpression latex={`${variableToLatex(encoding.variables[id] ?? id)} \\leftrightarrow ${formulaToLatex(parenthesizeBinaryFormula(definition))}`} />
        </div>
      )}
    </div>
  )
}
