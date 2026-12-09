{{/*
Chart name, truncated to the 63-character DNS label limit.
*/}}
{{- define "ai-data-analyst-agent.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" }}
{{- end }}

{{/*
Fully qualified app name. If the release name already contains the chart
name it is used as is.
*/}}
{{- define "ai-data-analyst-agent.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- $name := default .Chart.Name .Values.nameOverride }}
{{- if contains $name .Release.Name }}
{{- .Release.Name | trunc 63 | trimSuffix "-" }}
{{- else }}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" }}
{{- end }}
{{- end }}
{{- end }}

{{- define "ai-data-analyst-agent.chart" -}}
{{- printf "%s-%s" .Chart.Name .Chart.Version | replace "+" "_" | trunc 63 | trimSuffix "-" }}
{{- end }}

{{- define "ai-data-analyst-agent.labels" -}}
helm.sh/chart: {{ include "ai-data-analyst-agent.chart" . }}
{{ include "ai-data-analyst-agent.selectorLabels" . }}
app.kubernetes.io/component: web
app.kubernetes.io/part-of: ai-data-analyst-agent
app.kubernetes.io/version: {{ include "ai-data-analyst-agent.imageTag" . | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end }}

{{- define "ai-data-analyst-agent.selectorLabels" -}}
app.kubernetes.io/name: {{ include "ai-data-analyst-agent.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end }}

{{- define "ai-data-analyst-agent.imageTag" -}}
{{- default .Chart.AppVersion .Values.image.tag | trunc 63 }}
{{- end }}

{{/*
Image reference: repository@digest when a digest is set, otherwise
repository:tag (tag defaults to appVersion).
*/}}
{{- define "ai-data-analyst-agent.image" -}}
{{- if .Values.image.digest }}
{{- printf "%s@%s" .Values.image.repository .Values.image.digest }}
{{- else }}
{{- printf "%s:%s" .Values.image.repository (default .Chart.AppVersion .Values.image.tag) }}
{{- end }}
{{- end }}
