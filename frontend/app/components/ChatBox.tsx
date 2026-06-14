"use client";

import { useState, useRef, useEffect } from "react";
import { askQuestion } from "@/lib/api";
import { Message } from "@/types";
import MessageBubble from "./MessageBubble";

interface Props {
  sessionId: string;
}

const SUGGESTED_QUESTIONS = [
  "Summarize this document in 3 sentences.",
  "What are the main key points of this document?",
  "What is the conclusion or final takeaway of this document?",
];

export default function ChatBox({ sessionId }: Props) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [question, setQuestion] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");
  const [elapsedTime, setElapsedTime] = useState(0);
  const bottomRef = useRef<HTMLDivElement>(null);
  const timerRef = useRef<NodeJS.Timeout | null>(null);
  const startTimeRef = useRef<number>(0);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    if (isLoading) {
      setElapsedTime(0);
      startTimeRef.current = Date.now();
      timerRef.current = setInterval(() => {
        setElapsedTime((prev) => prev + 1);
      }, 1000);
    } else {
      if (timerRef.current) {
        clearInterval(timerRef.current);
        timerRef.current = null;
      }
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [isLoading]);

  const handleSubmit = async (text?: string) => {
    const q = (text || question).trim();
    if (!q || isLoading) return;

    const userMessage: Message = {
      role: "user",
      content: q,
    };

    setMessages((prev) => [...prev, userMessage]);
    setQuestion("");
    setError("");
    setIsLoading(true);
    startTimeRef.current = Date.now();

    try {
      const data = await askQuestion(sessionId, q);

      // زمان دقیق از لحظه ارسال تا دریافت جواب
      const duration = Math.round((Date.now() - startTimeRef.current) / 1000);

      const assistantMessage: Message = {
        role: "assistant",
        content: data.answer,
        duration,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err: any) {
      setError(err.message || "Failed to get answer.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="w-full max-w-xl mx-auto flex flex-col h-[500px] border border-gray-200 rounded-xl overflow-hidden bg-white">

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-4">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-center gap-4">
            <span className="text-4xl">💬</span>
            <p className="text-gray-400 text-sm">
              Ask anything about your PDF
            </p>

            {/* Suggested Questions */}
            <div className="flex flex-col gap-2 w-full mt-2">
              {SUGGESTED_QUESTIONS.map((q, index) => (
                <button
                  key={index}
                  onClick={() => handleSubmit(q)}
                  className="w-full text-left text-sm text-gray-600 bg-gray-50 hover:bg-blue-50 hover:text-blue-600 border border-gray-200 hover:border-blue-300 rounded-lg px-4 py-2 transition-colors"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          <>
            {messages.map((msg, index) => (
              <MessageBubble key={index} message={msg} />
            ))}
            {isLoading && (
              <div className="flex justify-start mb-4">
                <div className="bg-gray-100 rounded-2xl rounded-bl-none px-4 py-3">
                  <div className="flex items-center gap-2">
                    <div className="flex gap-1">
                      <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:0ms]" />
                      <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:150ms]" />
                      <span className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:300ms]" />
                    </div>
                    <span className="text-xs text-gray-400">
                      {elapsedTime}s
                    </span>
                  </div>
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </>
        )}
      </div>

      {/* Error */}
      {error && (
        <p className="text-xs text-red-500 text-center px-4 py-1">{error}</p>
      )}

      {/* Input Area */}
      <div className="border-t border-gray-200 p-3 flex gap-2">
        <textarea
          className="flex-1 resize-none border border-gray-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          placeholder="Ask a question about your PDF..."
          rows={2}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isLoading}
        />
        <button
          onClick={() => handleSubmit()}
          disabled={isLoading || !question.trim()}
          className="px-4 py-2 bg-blue-500 text-white rounded-lg text-sm font-medium hover:bg-blue-600 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          Send
        </button>
      </div>
    </div>
  );
}
