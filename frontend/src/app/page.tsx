"use client";

import { useEffect, useState } from "react";
import {
  Alert,
  Badge,
  Button,
  Card,
  Col,
  Container,
  Row,
  Spinner,
} from "react-bootstrap";
import { filesApi, alertsApi } from "@/api";
import { FileItem, AlertItem, PaginationMeta } from "@/types";
import { FileTable } from "@/components/FileTable";
import { AlertsTable } from "@/components/AlertsTable";
import { FileUploadModal } from "@/components/FileUploadModal";

const DEFAULT_PAGE_SIZE = 20;

export default function Page() {
  const [files, setFiles] = useState<FileItem[]>([]);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [filesMeta, setFilesMeta] = useState<PaginationMeta | null>(null);
  const [alertsMeta, setAlertsMeta] = useState<PaginationMeta | null>(null);
  const [filesPage, setFilesPage] = useState(1);
  const [alertsPage, setAlertsPage] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showUploadModal, setShowUploadModal] = useState(false);

  async function loadFiles(page: number) {
    try {
      const response = await filesApi.list({ page, per_page: DEFAULT_PAGE_SIZE });
      setFiles(response.data);
      setFilesMeta(response.meta);
    } catch (err) {
      throw err;
    }
  }

  async function loadAlerts(page: number) {
    try {
      const response = await alertsApi.list({ page, per_page: DEFAULT_PAGE_SIZE });
      setAlerts(response.data);
      setAlertsMeta(response.meta);
    } catch (err) {
      throw err;
    }
  }

  async function loadData() {
    setIsLoading(true);
    setError(null);

    try {
      await Promise.all([
        loadFiles(filesPage),
        loadAlerts(alertsPage),
      ]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Не удалось загрузить данные");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    void loadData();
  }, [filesPage, alertsPage]);

  async function handleUploadSuccess() {
    await loadFiles(1);
    setFilesPage(1);
  }

  function handleFilesPageChange(page: number) {
    setFilesPage(page);
  }

  function handleAlertsPageChange(page: number) {
    setAlertsPage(page);
  }

  return (
    <Container fluid className="py-4 px-4 bg-light min-vh-100">
      <Row className="justify-content-center">
        <Col xxl={10} xl={11}>
          <Card className="shadow-sm border-0 mb-4">
            <Card.Body className="p-4">
              <div className="d-flex justify-content-between align-items-start gap-3 flex-wrap">
                <div>
                  <h1 className="h3 mb-2">Управление файлами</h1>
                  <p className="text-secondary mb-0">
                    Загрузка файлов, просмотр статусов обработки и ленты алертов.
                  </p>
                </div>
                <div className="d-flex gap-2">
                  <Button
                    variant="outline-secondary"
                    onClick={() => void loadData()}
                  >
                    Обновить
                  </Button>
                  <Button
                    variant="primary"
                    onClick={() => setShowUploadModal(true)}
                  >
                    Добавить файл
                  </Button>
                </div>
              </div>
            </Card.Body>
          </Card>

          {error && (
            <Alert variant="danger" className="shadow-sm">
              {error}
            </Alert>
          )}

          <Card className="shadow-sm border-0 mb-4">
            <Card.Header className="bg-white border-0 pt-4 px-4">
              <div className="d-flex justify-content-between align-items-center">
                <h2 className="h5 mb-0">Файлы</h2>
                <Badge bg="secondary">{filesMeta?.total ?? 0}</Badge>
              </div>
            </Card.Header>
            <Card.Body className="px-4 pb-4">
              {isLoading ? (
                <div className="d-flex justify-content-center py-5">
                  <Spinner animation="border" />
                </div>
              ) : filesMeta ? (
                <FileTable
                  files={files}
                  meta={filesMeta}
                  onPageChange={handleFilesPageChange}
                />
              ) : null}
            </Card.Body>
          </Card>

          <Card className="shadow-sm border-0">
            <Card.Header className="bg-white border-0 pt-4 px-4">
              <div className="d-flex justify-content-between align-items-center">
                <h2 className="h5 mb-0">Алерты</h2>
                <Badge bg="secondary">{alertsMeta?.total ?? 0}</Badge>
              </div>
            </Card.Header>
            <Card.Body className="px-4 pb-4">
              {isLoading ? (
                <div className="d-flex justify-content-center py-5">
                  <Spinner animation="border" />
                </div>
              ) : alertsMeta ? (
                <AlertsTable
                  alerts={alerts}
                  meta={alertsMeta}
                  onPageChange={handleAlertsPageChange}
                />
              ) : null}
            </Card.Body>
          </Card>
        </Col>
      </Row>

      <FileUploadModal
        show={showUploadModal}
        onClose={() => setShowUploadModal(false)}
        onSuccess={handleUploadSuccess}
      />
    </Container>
  );
}
