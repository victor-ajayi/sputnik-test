import { api, API_BASE_URL } from "./client";
import { FileItem, PaginatedResponse } from "@/types";

export interface CreateFilePayload {
  title: string;
  file: File;
}

export interface ListFilesParams {
  page?: number;
  per_page?: number;
}

export const filesApi = {
  list: (params?: ListFilesParams) =>
    api.get<PaginatedResponse<FileItem>>("/files", params),

  create: (title: string, file: File): Promise<FileItem> => {
    const formData = new FormData();
    formData.append("title", title);
    formData.append("file", file);
    return api.post<FileItem>("/files", formData);
  },

  delete: (id: string) => api.delete(`/files/${id}`),

  getDownloadUrl: (id: string) => `${API_BASE_URL}/files/${id}/download`,
};
