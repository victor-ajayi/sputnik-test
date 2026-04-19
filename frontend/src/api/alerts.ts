import { api } from "./client";
import { AlertItem, PaginatedResponse } from "@/types";

export interface ListAlertsParams {
  page?: number;
  per_page?: number;
}

export const alertsApi = {
  list: (params?: ListAlertsParams) =>
    api.get<PaginatedResponse<AlertItem>>("/alerts", params),
};
