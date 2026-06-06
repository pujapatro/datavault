import axios, { AxiosError, type AxiosInstance } from "axios";
import { useStore } from "@/store/useStore";
import type {
  AuditLog, ColumnProfile, DataSource, DriftForecast, DriftResult, DQRule,
  Incident, IncidentComment, LineageGraph, Paginated, PipelineRun,
  PipelineSummary, ProfilingRun, ReportItem, RuleResult, SchedulerStatus,
  SchemaChangeEvent, User,
} from "@/types";

const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000/api";

const client: AxiosInstance = axios.create({ baseURL: BASE_URL });

client.interceptors.request.use((config) => {
  const token = useStore.getState().accessToken;
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

let refreshing: Promise<string | null> | null = null;

async function refreshAccess(): Promise<string | null> {
  const refresh = useStore.getState().refreshToken;
  if (!refresh) return null;
  try {
    const res = await axios.post(`${BASE_URL}/auth/refresh/`, { refresh });
    const access = res.data.access as string;
    useStore.getState().setAccessToken(access);
    return access;
  } catch {
    useStore.getState().logout();
    return null;
  }
}

client.interceptors.response.use(
  (r) => r,
  async (error: AxiosError) => {
    const original = error.config;
    if (error.response?.status === 401 && original && !(original as any)._retry) {
      (original as any)._retry = true;
      refreshing = refreshing || refreshAccess();
      const access = await refreshing;
      refreshing = null;
      if (access) {
        original.headers = original.headers ?? {};
        original.headers.Authorization = `Bearer ${access}`;
        return client(original);
      }
    }
    return Promise.reject(error);
  }
);

// ----------------------------------------------------------------- helpers
const unwrap = <T>(p: Promise<{ data: T }>) => p.then((r) => r.data);
const list = <T>(p: Promise<{ data: Paginated<T> }>) =>
  p.then((r) => r.data.results);

// ------------------------------------------------------------------- API
export const api = {
  // auth
  login: (username: string, password: string) =>
    unwrap<{ access: string; refresh: string; user: User }>(
      client.post("/auth/login/", { username, password })
    ),
  me: () => unwrap<User>(client.get("/auth/me/")),

  // catalog
  datasources: (params?: Record<string, string>) =>
    list<DataSource>(client.get("/catalog/datasources/", { params })),
  datasource: (id: number) =>
    unwrap<DataSource>(client.get(`/catalog/datasources/${id}/`)),
  createDatasource: (payload: Partial<DataSource>) =>
    unwrap<DataSource>(client.post("/catalog/datasources/", payload)),
  updateDatasource: (id: number, payload: Partial<DataSource>) =>
    unwrap<DataSource>(client.patch(`/catalog/datasources/${id}/`, payload)),
  deleteDatasource: (id: number) => client.delete(`/catalog/datasources/${id}/`),

  // pipeline
  runPipeline: (id: number) =>
    unwrap<PipelineSummary>(client.post(`/pipeline/run/${id}/`)),
  pipelineRuns: (id: number) =>
    list<PipelineRun>(client.get(`/pipeline/runs/${id}/`)),
  schedulerStatus: () =>
    unwrap<SchedulerStatus>(client.get("/pipeline/scheduler-status/")),

  // profiling
  profilingRuns: (id: number) =>
    list<ProfilingRun>(client.get(`/profiling/runs/${id}/`)),
  runColumns: (runId: number) =>
    list<ColumnProfile>(client.get(`/profiling/runs/${runId}/columns/`)),

  // rules  (NOTE: detail endpoint is /rules/detail/{id}/ to avoid colliding
  // with the per-datasource list at /rules/{datasource_id}/)
  rules: (datasourceId: number) =>
    list<DQRule>(client.get(`/rules/${datasourceId}/`)),
  ruleResults: (datasourceId: number) =>
    list<RuleResult>(client.get(`/rules/${datasourceId}/results/`)),
  createRule: (datasourceId: number, payload: Partial<DQRule>) =>
    unwrap<DQRule>(client.post(`/rules/${datasourceId}/`, payload)),
  updateRule: (ruleId: number, payload: Partial<DQRule>) =>
    unwrap<DQRule>(client.patch(`/rules/detail/${ruleId}/`, payload)),
  deleteRule: (ruleId: number) => client.delete(`/rules/detail/${ruleId}/`),

  // drift
  drift: (datasourceId: number) =>
    list<DriftResult>(client.get(`/drift/${datasourceId}/`)),
  driftForecast: (datasourceId: number) =>
    list<DriftForecast>(client.get(`/drift/${datasourceId}/forecast/`)),

  // schema
  schemaChanges: (datasourceId: number) =>
    list<SchemaChangeEvent>(client.get(`/schema/${datasourceId}/changes/`)),

  // incidents
  incidents: (params?: Record<string, string>) =>
    list<Incident>(client.get("/incidents/", { params })),
  incident: (id: number) => unwrap<Incident>(client.get(`/incidents/${id}/`)),
  resolveIncident: (id: number) =>
    unwrap<Incident>(client.patch(`/incidents/${id}/resolve/`)),
  incidentComments: (id: number) =>
    list<IncidentComment>(client.get(`/incidents/${id}/comments/`)),
  addComment: (id: number, content: string) =>
    unwrap<IncidentComment>(client.post(`/incidents/${id}/comments/`, { content })),

  // ai
  explainIncident: (incidentId: number) =>
    unwrap<Incident>(client.post("/ai/explain/", { incident_id: incidentId })),

  // lineage
  lineage: () => unwrap<LineageGraph>(client.get("/lineage/graph/")),

  // reports
  generateReport: (days = 7) =>
    unwrap<{ filename: string; download_url: string }>(
      client.post("/reports/generate/", { days })
    ),
  reportHistory: () => unwrap<ReportItem[]>(client.get("/reports/history/")),
  reportDownloadUrl: (filename: string) => `${BASE_URL}/reports/download/${filename}`,
  downloadReport: (filename: string) =>
    client
      .get(`/reports/download/${filename}`, { responseType: "blob" })
      .then((r) => r.data as Blob),

  // audit
  auditLogs: () => list<AuditLog>(client.get("/audit/logs/")),
};

export function apiErrorMessage(err: unknown): string {
  if (axios.isAxiosError(err)) {
    const data = err.response?.data as Record<string, unknown> | undefined;
    if (data?.detail) return String(data.detail);
    if (data) return Object.values(data).flat().join(" ");
    return err.message;
  }
  return "Unexpected error";
}

export { BASE_URL };
