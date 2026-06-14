const API_BASE = "/api";
const TIMEOUT_MS = 360000;

export interface UploadResponse {
  session_id: string;
  filename: string;
  page_count: number;
  image_count: number;
}

export interface ChatResponse {
  question: string;
  answer: string;
}

const ERROR_MESSAGES: Record<string, string> = {
  NO_FILE: "No file was provided. Please select a PDF file.",
  EMPTY_FILENAME: "The file name is empty. Please select a valid file.",
  INVALID_FILE_TYPE: "Invalid file type. Only PDF files are accepted.",
  PROCESSING_ERROR: "Could not process this PDF. The file may be corrupted or password-protected. Please try a different file.",
  NO_SESSION_ID: "Your session has expired. Please upload your PDF again.",
  EMPTY_QUESTION: "Question cannot be empty. Please type your question.",
  SESSION_NOT_FOUND: "Session not found. Please upload your PDF again to start a new session.",
  AI_ERROR: "The AI failed to generate a response. Please try asking your question again.",
  FILE_TOO_LARGE: "File is too large. Maximum allowed size is 10MB. Please upload a smaller PDF.",
};

function getErrorMessage(code: string, fallback: string): string {
  return ERROR_MESSAGES[code] || fallback;
}

async function fetchWithTimeout(
  url: string,
  options: RequestInit,
  timeoutMs: number
): Promise<Response> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const res = await fetch(url, { ...options, signal: controller.signal });
    return res;
  } catch (err: any) {
    if (err.name === "AbortError") {
      throw new Error("Request timed out. The PDF may be too large or the server is busy. Please try again.");
    }
    throw new Error("Cannot connect to server. Is the backend running?");
  } finally {
    clearTimeout(timer);
  }
}

export async function uploadPDF(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);

  const res = await fetchWithTimeout(
    `${API_BASE}/upload`,
    { method: "POST", body: formData },
    TIMEOUT_MS
  );

  if (res.status === 413) {
    throw new Error("File is too large. Maximum allowed size is 10MB. Please upload a smaller PDF.");
  }

  const text = await res.text();
  let json;
  try {
    json = JSON.parse(text);
  } catch {
    throw new Error("Unexpected server response. Please try again.");
  }

  if (json.error) {
    throw new Error(getErrorMessage(json.code, json.message));
  }

  return json.data;
}

export async function askQuestion(
  session_id: string,
  question: string
): Promise<ChatResponse> {
  const res = await fetchWithTimeout(
    `${API_BASE}/chat`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id, question }),
    },
    TIMEOUT_MS
  );

  const text = await res.text();
  let json;
  try {
    json = JSON.parse(text);
  } catch {
    throw new Error("Unexpected server response. Please try again.");
  }

  if (json.error) {
    throw new Error(getErrorMessage(json.code, json.message));
  }

  return json.data;
}
