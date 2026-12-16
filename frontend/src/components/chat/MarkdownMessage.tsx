import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

interface MarkdownMessageProps {
    content: string
}

export default function MarkdownMessage({
    content,
}: MarkdownMessageProps) {

    return (

        <div className="min-w-0 break-words
            text-sm leading-relaxed">

            <ReactMarkdown

                remarkPlugins={[remarkGfm]}

                skipHtml

                components={{

                    h1: ({ children }) => (
                        <h1 className="mb-4 mt-6
                            text-2xl font-bold">
                            {children}
                        </h1>
                    ),

                    h2: ({ children }) => (
                        <h2 className="mb-3 mt-5
                            text-xl font-bold">
                            {children}
                        </h2>
                    ),

                    h3: ({ children }) => (
                        <h3 className="mb-2 mt-4
                            text-lg font-semibold">
                            {children}
                        </h3>
                    ),

                    p: ({ children }) => (
                        <p className="my-3 leading-relaxed
                            first:mt-0 last:mb-0">
                            {children}
                        </p>
                    ),

                    strong: ({ children }) => (
                        <strong className="font-bold">
                            {children}
                        </strong>
                    ),

                    em: ({ children }) => (
                        <em className="italic">
                            {children}
                        </em>
                    ),

                    ul: ({ children }) => (
                        <ul className="my-3 list-disc
                            space-y-2 pl-6">
                            {children}
                        </ul>
                    ),

                    ol: ({ children }) => (
                        <ol className="my-3 list-decimal
                            space-y-2 pl-6">
                            {children}
                        </ol>
                    ),

                    li: ({ children }) => (
                        <li className="leading-relaxed">
                            {children}
                        </li>
                    ),

                    blockquote: ({ children }) => (
                        <blockquote className="my-4
                            border-l-4 border-[#8ba879]
                            pl-4 opacity-80">
                            {children}
                        </blockquote>
                    ),

                    code: ({ children, className }) => (
                        <code className={`${className || ''}
                            break-words rounded
                            bg-[var(--surface-secondary)]
                            px-1.5 py-0.5 font-mono text-xs`}>
                            {children}
                        </code>
                    ),

                    pre: ({ children }) => (
                        <pre className="my-4
                            overflow-x-auto rounded-xl
                            bg-[var(--surface-secondary)]
                            p-4">
                            {children}
                        </pre>
                    ),

                    table: ({ children }) => (
                        <div className="my-4 overflow-x-auto
                            rounded-xl border
                            border-[var(--border)]">

                            <table className="w-full
                                border-collapse text-sm">

                                {children}

                            </table>

                        </div>
                    ),

                    th: ({ children }) => (
                        <th className="border-b
                            border-[var(--border)]
                            bg-[var(--surface-secondary)]
                            px-4 py-3 text-left
                            font-semibold">

                            {children}

                        </th>
                    ),

                    td: ({ children }) => (
                        <td className="border-b
                            border-[var(--border)]
                            px-4 py-3">

                            {children}

                        </td>
                    ),

                    a: ({ children, href }) => (
                        <a
                            href={href}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="font-medium
                            text-[var(--primary)]
                            underline underline-offset-4"
                        >
                            {children}
                        </a>
                    ),

                    img: ({ alt }) => (
                        <span className="text-xs opacity-70">
                            [Image: {alt || 'External image'}]
                        </span>
                    ),

                    hr: () => (
                        <hr className="my-5
                            border-[var(--border)]" />
                    ),
                }}
            >

                {content}

            </ReactMarkdown>

        </div>
    )
}