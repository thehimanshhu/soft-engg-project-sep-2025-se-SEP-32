// utils/markdown.js
import MarkdownIt from 'markdown-it'
import DOMPurify from 'dompurify'

const md = new MarkdownIt({
  html: false,      // prevent raw HTML
  linkify: true,
  breaks: true,
})

export function renderMarkdown(text) {
  return DOMPurify.sanitize(md.render(text))
}
