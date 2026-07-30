'use client';

import { ExtractionResponse } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Badge } from './ui/badge';
import { Button } from './ui/button';
import { Download, Check, X, AlertTriangle, Clock } from 'lucide-react';

interface ExtractionResultsProps {
  result: ExtractionResponse;
}

export default function ExtractionResults({ result }: ExtractionResultsProps) {
  const downloadJSON = () => {
    const data = JSON.stringify(result, null, 2);
    const blob = new Blob([data], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `extraction_${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const getRiskColor = (level: string) => {
    switch (level) {
      case 'low': return 'success';
      case 'medium': return 'warning';
      case 'high': return 'destructive';
      default: return 'secondary';
    }
  };

  const getQualityColor = (quality: string) => {
    switch (quality) {
      case 'good': return 'success';
      case 'fair': return 'warning';
      case 'poor': return 'destructive';
      default: return 'secondary';
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Extraction Results</h2>
        <Button onClick={downloadJSON} variant="outline">
          <Download className="mr-2 h-4 w-4" />
          Download JSON
        </Button>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium">Validation</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              {result.validation_report.is_valid ? (
                <Check className="h-5 w-5 text-green-600" />
              ) : (
                <X className="h-5 w-5 text-red-600" />
              )}
              <span className="text-2xl font-bold">
                {result.validation_report.is_valid ? 'Valid' : 'Invalid'}
              </span>
            </div>
            <p className="text-xs text-gray-500 mt-1">
              Confidence: {(result.validation_report.overall_confidence * 100).toFixed(1)}%
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium">Fraud Risk</CardTitle>
          </CardHeader>
          <CardContent>
            <Badge variant={getRiskColor(result.fraud_report.risk_level) as any}>
              {result.fraud_report.risk_level.toUpperCase()}
            </Badge>
            <p className="text-xs text-gray-500 mt-2">
              Risk Score: {(result.fraud_report.overall_risk_score * 100).toFixed(1)}%
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-sm font-medium">Processing</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <Clock className="h-5 w-5 text-gray-500" />
              <span className="text-2xl font-bold">
                {result.inference_time_ms.toFixed(0)}ms
              </span>
            </div>
            <p className="text-xs text-gray-500 mt-1">
              Model: {result.model_used}
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Extracted Data */}
      <Card>
        <CardHeader>
          <CardTitle>Extracted Information</CardTitle>
          <CardDescription>
            Document Type: <Badge>{result.extracted_data.document_type}</Badge>
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Field label="Full Name" value={result.extracted_data.full_name} />
            <Field label="Document Number" value={result.extracted_data.document_number} />
            <Field label="Date of Birth" value={result.extracted_data.date_of_birth} />
            <Field label="Gender" value={result.extracted_data.gender} />
            <Field label="Father's Name" value={result.extracted_data.father_name} />
            <Field label="Address" value={result.extracted_data.address} full />
            <Field label="Issue Date" value={result.extracted_data.issue_date} />
            <Field label="Expiry Date" value={result.extracted_data.expiry_date} />
            <Field label="Issuing Authority" value={result.extracted_data.issuing_authority} />
            <Field label="Nationality" value={result.extracted_data.nationality} />
            <Field label="MRZ" value={result.extracted_data.mrz} full />
          </div>
        </CardContent>
      </Card>

      {/* Quality Report */}
      <Card>
        <CardHeader>
          <CardTitle>Image Quality Report</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <QualityMetric label="Overall Quality" value={result.quality_report.overall_quality} color={getQualityColor(result.quality_report.overall_quality)} />
            <QualityMetric label="Blur Score" value={result.quality_report.blur_score.toFixed(1)} />
            <QualityMetric label="Brightness" value={result.quality_report.brightness.toFixed(1)} />
            <QualityMetric label="Contrast" value={result.quality_report.contrast.toFixed(1)} />
            <QualityMetric label="Sharpness" value={result.quality_report.sharpness.toFixed(1)} />
            <QualityMetric label="Noise Level" value={result.quality_report.noise_level.toFixed(1)} />
            <QualityMetric label Dimensions={`${result.quality_report.dimensions.width}x${result.quality_report.dimensions.height}`} value="" />
            <QualityMetric label="File Size" value={`${(result.quality_report.file_size / 1024).toFixed(1)} KB`} />
          </div>
        </CardContent>
      </Card>

      {/* Validation Report */}
      <Card>
        <CardHeader>
          <CardTitle>Field Validation</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {result.validation_report.field_validations.map((validation, idx) => (
              <div key={idx} className="flex items-center justify-between p-3 rounded-lg bg-gray-50 dark:bg-gray-800">
                <div className="flex items-center gap-3">
                  {validation.is_valid ? (
                    <Check className="h-5 w-5 text-green-600" />
                  ) : (
                    <X className="h-5 w-5 text-red-600" />
                  )}
                  <span className="font-medium capitalize">{validation.field.replace(/_/g, ' ')}</span>
                </div>
                {validation.error_message && (
                  <Badge variant="destructive">{validation.error_message}</Badge>
                )}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Fraud Indicators */}
      {result.fraud_report.fraud_indicators.length > 0 && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <AlertTriangle className="h-5 w-5 text-yellow-600" />
              Fraud Indicators
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {result.fraud_report.fraud_indicators.map((indicator, idx) => (
                <div key={idx} className="p-4 rounded-lg border border-yellow-200 bg-yellow-50 dark:border-yellow-800 dark:bg-yellow-950">
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-medium capitalize">{indicator.indicator_type.replace(/_/g, ' ')}</span>
                    <Badge variant={getRiskColor(indicator.severity) as any}>
                      {indicator.severity}
                    </Badge>
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-400">{indicator.description}</p>
                  <p className="text-xs text-gray-500 mt-1">
                    Confidence: {(indicator.confidence * 100).toFixed(1)}%
                  </p>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Reasoning */}
      <Card>
        <CardHeader>
          <CardTitle>Model Reasoning</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-gray-700 dark:text-gray-300">{result.reasoning.reasoning}</p>
          {result.reasoning.suspicious_fields.length > 0 && (
            <div className="mt-4">
              <p className="text-sm font-medium mb-2">Suspicious Fields:</p>
              <div className="flex flex-wrap gap-2">
                {result.reasoning.suspicious_fields.map((field, idx) => (
                  <Badge key={idx} variant="destructive">{field}</Badge>
                ))}
              </div>
            </div>
          )}
          {result.reasoning.missing_fields.length > 0 && (
            <div className="mt-4">
              <p className="text-sm font-medium mb-2">Missing Fields:</p>
              <div className="flex flex-wrap gap-2">
                {result.reasoning.missing_fields.map((field, idx) => (
                  <Badge key={idx} variant="secondary">{field}</Badge>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

function Field({ label, value, full = false }: { label: string; value?: string | null; full?: boolean }) {
  return (
    <div className={full ? 'md:col-span-2' : ''}>
      <label className="text-sm font-medium text-gray-500 dark:text-gray-400">{label}</label>
      <p className="mt-1 text-sm">{value || '—'}</p>
    </div>
  );
}

function QualityMetric({ label, value, color }: { label: string; value: string; color?: string }) {
  return (
    <div>
      <label className="text-sm font-medium text-gray-500 dark:text-gray-400">{label}</label>
      <div className="mt-1">
        {color && value ? (
          <Badge variant={color as any}>{value}</Badge>
        ) : (
          <p className="text-sm">{value}</p>
        )}
      </div>
    </div>
  );
}
