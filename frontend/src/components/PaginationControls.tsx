import { Pagination } from "react-bootstrap";
import { PaginationMeta } from "@/types";

interface PaginationControlsProps {
  meta: PaginationMeta;
  onPageChange: (page: number) => void;
}

export function PaginationControls({ meta, onPageChange }: PaginationControlsProps) {
  if (meta.total_pages <= 1) {
    return null;
  }

  const pages: (number | "ellipsis")[] = [];
  const { page, total_pages } = meta;

  if (total_pages <= 7) {
    for (let i = 1; i <= total_pages; i++) {
      pages.push(i);
    }
  } else {
    pages.push(1);

    if (page > 3) {
      pages.push("ellipsis");
    }

    const start = Math.max(2, page - 1);
    const end = Math.min(total_pages - 1, page + 1);

    for (let i = start; i <= end; i++) {
      pages.push(i);
    }

    if (page < total_pages - 2) {
      pages.push("ellipsis");
    }

    pages.push(total_pages);
  }

  return (
    <Pagination className="mb-0 justify-content-center">
      <Pagination.Prev
        disabled={!meta.has_prev}
        onClick={() => onPageChange(page - 1)}
      />

      {pages.map((p, idx) =>
        p === "ellipsis" ? (
          <Pagination.Ellipsis key={`ellipsis-${idx}`} disabled />
        ) : (
          <Pagination.Item
            key={p}
            active={p === page}
            onClick={() => onPageChange(p)}
          >
            {p}
          </Pagination.Item>
        )
      )}

      <Pagination.Next
        disabled={!meta.has_next}
        onClick={() => onPageChange(page + 1)}
      />
    </Pagination>
  );
}
