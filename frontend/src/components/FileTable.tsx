import { Button, Table } from "react-bootstrap";
import { FileItem, PaginationMeta } from "@/types";
import { formatDate, formatSize, getProcessingVariant } from "@/utils/formatters";
import { filesApi } from "@/api";
import { PaginationControls } from "./PaginationControls";

interface FileTableProps {
  files: FileItem[];
  meta: PaginationMeta;
  onPageChange: (page: number) => void;
}

export function FileTable({ files, meta, onPageChange }: FileTableProps) {
  return (
    <>
      <div className="table-responsive">
        <Table hover bordered className="align-middle mb-0">
          <thead className="table-light">
            <tr>
              <th>Название</th>
              <th>Файл</th>
              <th>MIME</th>
              <th>Размер</th>
              <th>Статус</th>
              <th>Проверка</th>
              <th>Создан</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {files.length === 0 ? (
              <tr>
                <td colSpan={8} className="text-center py-4 text-secondary">
                  Файлы пока не загружены
                </td>
              </tr>
            ) : (
              files.map((file) => (
                <tr key={file.id}>
                  <td>
                    <div className="fw-semibold">{file.title}</div>
                    <div className="small text-secondary">{file.id}</div>
                  </td>
                  <td>{file.original_name}</td>
                  <td>{file.mime_type}</td>
                  <td>{formatSize(file.size)}</td>
                  <td>
                    <span className={`badge bg-${getProcessingVariant(file.processing_status)}`}>
                      {file.processing_status}
                    </span>
                  </td>
                  <td>
                    <div className="d-flex flex-column gap-1">
                      <span
                        className={`badge bg-${file.requires_attention ? "warning" : "success"}`}
                      >
                        {file.scan_status ?? "pending"}
                      </span>
                      <span className="small text-secondary">
                        {file.scan_details ?? "Ожидает обработки"}
                      </span>
                    </div>
                  </td>
                  <td>{formatDate(file.created_at)}</td>
                  <td className="text-nowrap">
                    <Button
                      as="a"
                      href={filesApi.getDownloadUrl(file.id)}
                      variant="outline-primary"
                      size="sm"
                    >
                      Скачать
                    </Button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </Table>
      </div>
      <div className="d-flex justify-content-between align-items-center mt-3 px-1">
        <span className="text-secondary small">
          Показано {files.length} из {meta.total}
        </span>
        <PaginationControls meta={meta} onPageChange={onPageChange} />
      </div>
    </>
  );
}
