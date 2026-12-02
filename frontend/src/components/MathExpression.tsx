import katex from 'katex'
import { memo } from 'react'

const markupCache = new Map<string, string>()
const maxCachedExpressions = 512

function renderMath(latex: string, display: boolean): string {
  const key = `${display}:${latex}`
  const cached = markupCache.get(key)
  if (cached !== undefined) return cached

  const html = katex.renderToString(latex, {
    displayMode: display,
    throwOnError: false,
    trust: false,
  })
  if (markupCache.size >= maxCachedExpressions) {
    const oldest = markupCache.keys().next()
    if (!oldest.done) markupCache.delete(oldest.value)
  }
  markupCache.set(key, html)
  return html
}

export default memo(function MathExpression({ latex, display = false }: { latex: string; display?: boolean }) {
  const Tag = display ? 'div' : 'span'
  return (
    <Tag
      className={display ? 'logic-math logic-display overflow-x-auto' : 'logic-math'}
      dangerouslySetInnerHTML={{ __html: renderMath(latex, display) }}
    />
  )
})
