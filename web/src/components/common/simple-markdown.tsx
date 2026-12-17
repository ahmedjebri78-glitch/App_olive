import { Fragment, type ReactNode } from "react";
import { cn } from "@/lib/utils";

/**
 * Renders the small Markdown subset the assistant uses (headings, bullet / numbered lists, **bold**, *italic*)
 * as React elements — no HTML injection, so model output can never run scripts.
 */
export function SimpleMarkdown({ text, className }: { text: string; className?: string }) {
  const blocks: ReactNode[] = [];
  let list: { ordered: boolean; items: string[] } | null = null;

  const flush = () => {
    if (!list) return;
    const Tag = list.ordered ? "ol" : "ul";
    blocks.push(
      <Tag key={`l${blocks.length}`} className={cn("space-y-1 ps-5", list.ordered ? "list-decimal" : "list-disc")}>
        {list.items.map((it, i) => (
          <li key={i}>{inline(it)}</li>
        ))}
      </Tag>,
    );
    list = null;
  };

  for (const raw of text.replace(/\r/g, "").split("\n")) {
    const line = raw.trimEnd();
    const bullet = /^\s*[-*•]\s+(.*)$/.exec(line);
    const numbered = /^\s*\d+[.)]\s+(.*)$/.exec(line);
    const heading = /^\s*#{1,6}\s+(.*)$/.exec(line);
    if (bullet || numbered) {
      const ordered = !!numbered;
      if (list && list.ordered !== ordered) flush();
      list ??= { ordered, items: [] };
      list.items.push((bullet ?? numbered)![1]);
      continue;
    }
    flush();
    if (!line.trim()) continue;
    if (heading) {
      blocks.push(
        <p key={`h${blocks.length}`} className="pt-1 font-semibold text-primary">
          {inline(heading[1])}
        </p>,
      );
    } else {
      blocks.push(<p key={`p${blocks.length}`}>{inline(line)}</p>);
    }
  }
  flush();

  return (
    <div className={cn("space-y-2 leading-relaxed", className)} dir="auto">
      {blocks}
    </div>
  );
}

function inline(s: string): ReactNode {
  // **bold** first, then *italic* inside the remaining text.
  return s.split(/(\*\*[^*]+\*\*)/g).map((part, i) =>
    part.startsWith("**") && part.endsWith("**") && part.length > 4 ? (
      <strong key={i}>{part.slice(2, -2)}</strong>
    ) : (
      <Fragment key={i}>
        {part.split(/(\*[^*\s][^*]*\*)/g).map((p, j) =>
          p.length > 2 && p.startsWith("*") && p.endsWith("*") ? <em key={j}>{p.slice(1, -1)}</em> : <Fragment key={j}>{p}</Fragment>,
        )}
      </Fragment>
    ),
  );
}
