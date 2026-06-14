"use client";

import { PDFInfo } from "@/types";

interface Props {
  pdfInfo: PDFInfo;
}

export default function StatusBar({ pdfInfo }: Props) {
  return (
    <div className="w-full max-w-xl mx-auto bg-green-50 border border-green-200 rounded-xl px-4 py-3">
      <div className="flex items-center gap-2 mb-1">
        <span className="text-green-500">✅</span>
        <p className="text-sm font-semibold text-green-700">
          PDF Loaded Successfully
        </p>
      </div>
      <div className="flex gap-4 text-xs text-gray-500 mt-1">
        <span>📄 {pdfInfo.filename}</span>
        <span>📑 {pdfInfo.page_count} pages</span>
        <span>🖼️ {pdfInfo.image_count} images</span>
      </div>
    </div>
  );
}
