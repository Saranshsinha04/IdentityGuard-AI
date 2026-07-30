'use client';

import { useState } from 'react';
import Header from '@/components/Header';
import DocumentUpload from '@/components/DocumentUpload';
import ExtractionResults from '@/components/ExtractionResults';
import { ExtractionResponse } from '@/lib/api';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { FileText, Shield, Zap, BarChart3 } from 'lucide-react';

export default function Home() {
  const [result, setResult] = useState<ExtractionResponse | null>(null);

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-950">
      <Header />
      
      <main className="container mx-auto px-4 py-8">
        {!result ? (
          <>
            {/* Hero Section */}
            <div className="text-center mb-12">
              <h1 className="text-4xl font-bold mb-4">
                AI-Powered Document Intelligence
              </h1>
              <p className="text-lg text-gray-600 dark:text-gray-400 max-w-2xl mx-auto">
                Extract, verify, and analyze identity documents using state-of-the-art Vision Language Models
              </p>
            </div>

            {/* Features */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-12">
              <Card>
                <CardHeader>
                  <FileText className="h-8 w-8 text-primary-600 mb-2" />
                  <CardTitle className="text-lg">Smart Extraction</CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription>
                    Extract structured data from any identity document using advanced VLMs
                  </CardDescription>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <Shield className="h-8 w-8 text-primary-600 mb-2" />
                  <CardTitle className="text-lg">Fraud Detection</CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription>
                    Detect manipulated documents with AI-powered fraud analysis
                  </CardDescription>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <Zap className="h-8 w-8 text-primary-600 mb-2" />
                  <CardTitle className="text-lg">Real-time Validation</CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription>
                    Validate document formats and fields instantly with rule-based checks
                  </CardDescription>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <BarChart3 className="h-8 w-8 text-primary-600 mb-2" />
                  <CardTitle className="text-lg">Model Comparison</CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription>
                    Compare Florence-2 and Qwen2.5-VL performance on your documents
                  </CardDescription>
                </CardContent>
              </Card>
            </div>

            {/* Upload Section */}
            <div className="max-w-3xl mx-auto">
              <DocumentUpload onResult={setResult} />
            </div>
          </>
        ) : (
          <div className="max-w-5xl mx-auto">
            <button
              onClick={() => setResult(null)}
              className="mb-6 text-sm text-gray-600 hover:text-gray-900 dark:text-gray-400 dark:hover:text-gray-100"
            >
              ← Upload another document
            </button>
            <ExtractionResults result={result} />
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 bg-white dark:border-gray-800 dark:bg-gray-900 mt-12">
        <div className="container mx-auto px-4 py-6 text-center text-sm text-gray-500 dark:text-gray-400">
          <p>IdentityGuard AI - Vision-Language Document Intelligence Platform</p>
          <p className="mt-1">Built with Florence-2 & Qwen2.5-VL</p>
        </div>
      </footer>
    </div>
  );
}
