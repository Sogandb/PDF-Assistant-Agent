"use client";

import { useState } from "react";
import { uploadPDF } from "@/lib/api";
import { PDFInfo } from "@/types";

interface Props {
  onUploadSuccess: (info: PDFInfo) => void;
}

export default function PDFUploader({ onUploadSuccess }: Props) {
  const [isDragging, setIsDragging] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  const handleFile = async (file: File) => {
    if (!file.name.endsWith(".pdf")) {
      setError("Only PDF files are allowed.");
      return;
    }

    setError("");
    setIsLoading(true);

    try {
      const data = await uploadPDF(file);
      onUploadSuccess(data);
    } catch (err: any) {
      setError(err.message || "Failed to upload PDF.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleFile(file);
  };

  return (
    <div className="w-full max-w-xl mx-auto">
      <label
        className={`flex flex-col items-center justify-center w-full h-48 border-2 border-dashed rounded-xl cursor-pointer transition-colors
          ${isDragging
            ? "border-blue-500 bg-blue-50"
            : "border-gray-300 bg-gray-50 hover:bg-gray-100"
          }`}
        onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
      >
        {isLoading ? (
          <div className="flex flex-col items-center gap-2">
            <div className="w-8 h-8 border-4 border-blue-500 border-t-transparent rounded-full animate-spin" />
            <p className="text-sm text-gray-500">Processing PDF...</p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2">
            <span className="text-4xl">📄</span>
            <p className="text-sm text-gray-600">
              Drag & drop your PDF here, or{" "}
              <span className="text-blue-500 font-medium">browse</span>
            </p>
            <p className="text-xs text-gray-400">Max size: 10MB</p>
          </div>
        )}
        <input
          type="file"
          accept="application/pdf,.pdf"
          className="hidden"
          onChange={handleChange}
          disabled={isLoading}
        />
      </label>

      {error && (
        <p className="mt-2 text-sm text-red-500 text-center">{error}</p>
      )}
    </div>
  );
}
