export type Role = "admin" | "steward" | "viewer";

export interface User {
  id: number;
  username: string;
  email: string;
  role: Role;
  domain: string;
  is_active: boolean;
  date_joined: string;
}

export type ConnectorType =
  | "csv" | "postgres" | "snowflake" | "filesystem" | "api";

export type Sensitivity = "public" | "internal" | "confidential" | "restricted";

export interface DataSource {
  id: number;
  name: string;
  description: string;
  connector_type: ConnectorType;
  connection_config: Record<string, unknown>;
  owner: number | null;
  owner_username: string | null;
  sensitivity: Sensitivity;
  tags: string[];
  is_active: boolean;
  created_at: string;
  updated_at: string;
  latest_dq_score: number | null;
  open_incidents: number;
  last_run_at: string | null;
}

export interface ColumnProfile {
  id: number;
  profiling_run: number;
  column_name: string;
  null_count: number;
  null_rate: number;
  distinct_count: number;
  cardinality_ratio: number;
  detected_type: string;
  type_mismatch_rate: number;
  pattern_match_rate: number;
  mean: number | null;
  median: number | null;
  std_dev: number | null;
  skewness: number | null;
  p5: number | null;
  p25: number | null;
  p75: number | null;
  p95: number | null;
  min_val: string | null;
  max_val: string | null;
}

export interface ProfilingRun {
  id: number;
  datasource: number;
  connector_run: number | null;
  run_at: string;
  row_count: number;
  column_count: number;
  overall_dq_score: number;
  status: string;
}

export type RuleType =
  | "null_rate" | "outlier_rate" | "uniqueness" | "range"
  | "freshness" | "custom_sql" | "referential";

export type Severity = "critical" | "high" | "medium" | "low";

export interface DQRule {
  id: number;
  datasource: number;
  name: string;
  rule_type: RuleType;
  column_name: string | null;
  severity: Severity;
  threshold: number | null;
  sql_assertion: string | null;
  is_enabled: boolean;
  created_by: number | null;
  created_at: string;
}

export interface RuleResult {
  id: number;
  rule: number;
  rule_name: string;
  severity: Severity;
  profiling_run: number;
  passed: boolean;
  actual_value: number | null;
  threshold_value: number | null;
  evaluated_at: string;
  failure_message: string;
}

export type DriftStatus = "none" | "warning" | "significant" | "critical";

export interface DriftResult {
  id: number;
  datasource: number;
  column_name: string;
  ks_statistic: number | null;
  ks_pvalue: number | null;
  psi_score: number | null;
  chi_square_statistic: number | null;
  drift_status: DriftStatus;
  baseline_run: number | null;
  current_run: number | null;
  run_at: string;
}

export interface DriftForecast {
  id: number;
  datasource: number;
  column_name: string;
  metric_name: string;
  forecast_date: string;
  predicted_value: number;
  lower_bound: number;
  upper_bound: number;
  will_breach_threshold: boolean;
}

export type IncidentSeverity = "p1" | "p2" | "p3" | "p4";
export type IncidentStatus = "open" | "investigating" | "resolved" | "ignored";

export interface Incident {
  id: number;
  datasource: number;
  datasource_name: string;
  title: string;
  description: string;
  severity: IncidentSeverity;
  status: IncidentStatus;
  assigned_to: number | null;
  assigned_username: string | null;
  sla_deadline: string | null;
  created_at: string;
  resolved_at: string | null;
  rule_result: number | null;
  drift_result: number | null;
  schema_change: number | null;
  ai_explanation: string;
  sla_breached: boolean;
  comment_count: number;
}

export interface IncidentComment {
  id: number;
  incident: number;
  author: number | null;
  author_username: string | null;
  content: string;
  created_at: string;
}

export interface SchemaChangeEvent {
  id: number;
  datasource: number;
  change_type: string;
  column_name: string;
  before_state: Record<string, unknown> | null;
  after_state: Record<string, unknown> | null;
  is_breaking: boolean;
  detected_at: string;
}

export interface PipelineRun {
  id: number;
  datasource: number;
  datasource_name: string;
  triggered_by: string;
  status: string;
  started_at: string;
  completed_at: string | null;
  summary: PipelineSummary;
}

export interface PipelineSummary {
  rows_ingested: number;
  columns_profiled: number;
  rules_passed: number;
  rules_failed: number;
  drift_alerts: number;
  schema_changes: number;
  incidents_created: number;
  forecasts_created: number;
  error?: string;
}

export interface LineageNode {
  id: number;
  label: string;
  node_type: string;
  datasource_id: number | null;
  dq_score: number | null;
  open_incidents: number;
  metadata: Record<string, unknown>;
}

export interface LineageEdge {
  source: number;
  target: number;
  description: string;
}

export interface LineageGraph {
  nodes: LineageNode[];
  edges: LineageEdge[];
}

export interface SchedulerStatus {
  running: boolean;
  next_run: string | null;
  jobs: { id: string; name: string; next_run: string | null }[];
}

export interface AuditLog {
  id: number;
  username: string | null;
  action: string;
  resource_type: string;
  resource_id: string;
  before_state: Record<string, unknown> | null;
  after_state: Record<string, unknown> | null;
  ip_address: string | null;
  timestamp: string;
}

export interface ReportItem {
  filename: string;
  size_kb: number;
  download_url: string;
}

export interface Paginated<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}
// refactor type 4
// refactor type 9
// refactor type 10
// refactor type 12
// refactor type 14
