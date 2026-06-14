"use client";

import { useState } from "react";
import PDFUploader from "./components/PDFUploader";
import ChatBox from "./components/ChatBox";
import StatusBar from "./components/StatusBar";
import { PDFInfo } from "@/types";

export default function Home() {
  const [pdfInfo, setPdfInfo] = useState<PDFInfo | null>(null);
  const [chatKey, setChatKey] = useState(0);

  const handleUploadSuccess = (info: PDFInfo) => {
    setPdfInfo(info);
    setChatKey((prev) => prev + 1);
  };

  const handleReset = () => {
    setPdfInfo(null);
    setChatKey((prev) => prev + 1);
  };

  return (
    <main className="min-h-screen bg-gradient-to-br from-blue-50 to-gray-100 flex flex-col items-center justify-center">
      <div className="w-full max-w-2xl px-4">

        {/* Header */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-800 mb-2">
            📄 PDF Assistant
          </h1>
          <p className="text-gray-500 text-sm">
            Upload a PDF and ask anything about its content
          </p>
        </div>

        {/* Main Section */}
        {!pdfInfo ? (
          <PDFUploader onUploadSuccess={handleUploadSuccess} />
        ) : (
          <div className="flex flex-col gap-6">
            <StatusBar pdfInfo={pdfInfo} />
            <ChatBox key={chatKey} sessionId={pdfInfo.session_id} />
            <button
              onClick={handleReset}
              className="text-xs text-gray-400 hover:text-gray-600 text-center transition-colors"
            >
              Upload a different PDF
            </button>
          </div>
        )}

      </div>
    </main>
  );
}
