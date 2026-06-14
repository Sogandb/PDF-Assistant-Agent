"use client";

import { Message } from "@/types";

interface Props {
  message: Message;
}

export default function MessageBubble({ message }: Props) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"} mb-4`}>
      <div
        className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed
          ${isUser
            ? "bg-blue-500 text-white rounded-br-none"
            : "bg-gray-100 text-gray-800 rounded-bl-none"
          }`}
      >
        {!isUser && (
          <p className="text-xs font-semibold text-blue-500 mb-1">
            PDF Assistant
          </p>
        )}
        <p className="whitespace-pre-wrap">{message.content}</p>
        {!isUser && message.duration !== undefined && (
          <p className="text-xs text-gray-400 mt-2">
            ⏱ Answered in {message.duration}s
          </p>
        )}
      </div>
    </div>
  );
}
