'use client';

import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, X, FileImage, Loader2 } from 'lucide-react';
import { Button } from './ui/button';
import { Badge } from './ui/badge';
import { apiService, ExtractionResponse } from '@/lib/api';
import Image from 'next/image';

interface DocumentUploadProps {
  onResult: (result: ExtractionResponse) => void;
}

export default function DocumentUpload({ onResult }: DocumentUploadProps) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [model, setModel] = useState<'florence2' | 'qwen2_vl'>('florence2');
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      const selectedFile = acceptedFiles[0];
      setFile(selectedFile);
      setError(null);
      
      // Create preview
      const reader = new FileReader();
      reader.onload = (e) => {
        setPreview(e.target?.result as string);
      };
      reader.readAsDataURL(selectedFile);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.png', '.jpg', '.jpeg', '.tiff', '.bmp'],
      'application/pdf': ['.pdf'],
    },
    maxFiles: 1,
  });

  const handleExtract = async () => {
    if (!file) return;

    setLoading(true);
    setError(null);

    try {
      const result = await apiService.extractDocument(file, model);
      onResult(result);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to extract document');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setFile(null);
    setPreview(null);
    setError(null);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-2xl font-bold">Upload Document</h2>
        <div className="flex items-center gap-2">
          <label className="text-sm font-medium">Model:</label>
          <select
            value={model}
            onChange={(e) => setModel(e.target.value as 'florence2' | 'qwen2_vl')}
            className="rounded-md border border-gray-300 px-3 py-1.5 text-sm dark:border-gray-700 dark:bg-gray-800"
          >
            <option value="florence2">Florence-2</option>
            <option value="qwen2_vl">Qwen2.5-VL</option>
          </select>
        </div>
      </div>

      {!file ? (
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
            isDragActive
              ? 'border-primary-500 bg-primary-50 dark:bg-primary-950'
              : 'border-gray-300 hover:border-gray-400 dark:border-gray-700'
          }`}
        >
          <input {...getInputProps()} />
          <Upload className="mx-auto h-12 w-12 text-gray-400 mb-4" />
          <p className="text-lg font-medium mb-2">
            {isDragActive ? 'Drop the document here' : 'Drag & drop a document'}
          </p>
          <p className="text-sm text-gray-500 dark:text-gray-400">
            Supports PNG, JPG, JPEG, TIFF, BMP, PDF
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          <div className="relative">
            {preview && (
              <div className="relative h-64 w-full rounded-lg overflow-hidden bg-gray-100 dark:bg-gray-800">
                <Image
                  src={preview}
                  alt="Document preview"
                  fill
                  className="object-contain"
                />
              </div>
            )}
            <Button
              variant="destructive"
              size="icon"
              className="absolute top-2 right-2"
              onClick={handleClear}
            >
              <X className="h-4 w-4" />
            </Button>
          </div>

          <div className="flex items-center gap-2">
            <FileImage className="h-5 w-5 text-gray-500" />
            <span className="text-sm font-medium">{file.name}</span>
            <Badge variant="secondary">{(file.size / 1024 / 1024).toFixed(2)} MB</Badge>
          </div>

          <div className="flex gap-2">
            <Button onClick={handleExtract} disabled={loading} className="flex-1">
              {loading ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Processing...
                </>
              ) : (
                'Extract Information'
              )}
            </Button>
            <Button variant="outline" onClick={handleClear}>
              Clear
            </Button>
          </div>

          {error && (
            <div className="p-4 bg-red-50 border border-red-200 rounded-lg dark:bg-red-950 dark:border-red-800">
              <p className="text-sm text-red-800 dark:text-red-200">{error}</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
