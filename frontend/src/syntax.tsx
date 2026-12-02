import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import Markdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

import syntax from '../../docs/syntax.md?raw'
import Header from './components/Header'
import './index.css'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <Header page="syntax" />
    <main className="mx-auto max-w-3xl px-5 py-8 sm:px-8 sm:py-12">
      <article className="syntax-reference">
        <Markdown
          remarkPlugins={[remarkGfm]}
          components={{ pre: ({ node: _node, ...props }) => <pre {...props} tabIndex={0} /> }}
        >
          {syntax}
        </Markdown>
      </article>
    </main>
  </StrictMode>,
)
