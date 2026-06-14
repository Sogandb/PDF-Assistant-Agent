export interface PDFInfo {
  session_id: string;
  filename: string;
  page_count: number;
  image_count: number;
}

export interface Message {
  role: "user" | "assistant";
  content: string;
  duration?: number; // زمان پردازش به ثانیه — فقط برای assistant
}
