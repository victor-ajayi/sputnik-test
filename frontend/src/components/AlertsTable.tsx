import { Table } from "react-bootstrap";
import { AlertItem, PaginationMeta } from "@/types";
import { formatDate, getLevelVariant } from "@/utils/formatters";
import { PaginationControls } from "./PaginationControls";

interface AlertsTableProps {
  alerts: AlertItem[];
  meta: PaginationMeta;
  onPageChange: (page: number) => void;
}

export function AlertsTable({ alerts, meta, onPageChange }: AlertsTableProps) {
  return (
    <>
      <div className="table-responsive">
        <Table hover bordered className="align-middle mb-0">
          <thead className="table-light">
            <tr>
              <th>ID</th>
              <th>File ID</th>
              <th>Уровень</th>
              <th>Сообщение</th>
              <th>Создан</th>
            </tr>
          </thead>
          <tbody>
            {alerts.length === 0 ? (
              <tr>
                <td colSpan={5} className="text-center py-4 text-secondary">
                  Алертов пока нет
                </td>
              </tr>
            ) : (
              alerts.map((item) => (
                <tr key={item.id}>
                  <td>{item.id}</td>
                  <td className="small">{item.file_id}</td>
                  <td>
                    <span className={`badge bg-${getLevelVariant(item.level)}`}>
                      {item.level}
                    </span>
                  </td>
                  <td>{item.message}</td>
                  <td>{formatDate(item.created_at)}</td>
                </tr>
              ))
            )}
          </tbody>
        </Table>
      </div>
      <div className="d-flex justify-content-between align-items-center mt-3 px-1">
        <span className="text-secondary small">
          Показано {alerts.length} из {meta.total}
        </span>
        <PaginationControls meta={meta} onPageChange={onPageChange} />
      </div>
    </>
  );
}
