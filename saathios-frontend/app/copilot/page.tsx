"use client";

import { useState } from "react";

import AgentBadge from "@/components/chat/AgentBadge"
import MessageBubble from "@/components/chat/MessageBubble";
import PromptSuggestions from "@/components/chat/PromptSuggestions";
import Sidebar from "@/components/layout/Sidebar";
import ConversationNav from "@/components/layout/ConversationNav";

type Message = {
  role: "user" | "assistant";
  content: string;
  agent?: string;
};

export default function Home() {
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(false);

  const [messages, setMessages] = useState<Message[]>([]);
  const startNewChat = () => {
    setMessages([]);
    setQuery("");
  };

  async function sendMessage(customQuery?: string) {
    const finalQuery = customQuery || query;

    if (!finalQuery.trim()) return;

    setMessages((prev) => [
      ...prev,
      {
        role: "user",
        content: finalQuery,
      },
    ]);

    setQuery("");
    setLoading(true);

    try {
      const response = await fetch(
        "http://localhost:8000/chat",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            query: finalQuery,
          }),
        }
      );

      const data = await response.json();

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: data.answer,
          agent: data.agent || "HR Copilot",
        },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: "Failed to connect to backend.",
        },
      ]);
    }

    setLoading(false);
  }

  return (
  <div className="flex h-screen bg-zinc-950 text-white">

    {/* Sidebar */}

    <Sidebar
      onPromptClick={(prompt) =>
        sendMessage(prompt)
      }
      onNewChat={startNewChat}
    />

    {/* Main Content */}

    <main className="flex-1 overflow-y-auto">

      <div className="max-w-5xl mx-auto p-8">

        {/* Hero */}

        <div className="mb-10">

          <h1 className="text-5xl font-bold mb-3">
            SaathiOS
          </h1>

          <p className="text-zinc-400 text-lg">
            AI-Native HR Intelligence Platform
          </p>

        </div>

        {/* Suggestions */}

        <PromptSuggestions
          onSelect={(prompt) =>
            sendMessage(prompt)
          }
        />

        {/* Empty State */}

        {messages.length === 0 && (
          <div className="mb-12 mt-12">

            <h2 className="text-3xl font-semibold mb-3">
              Hello Anjali 👋
            </h2>

            <p className="text-zinc-400">
              Ask anything about recruitment,
              onboarding, performance,
              payroll, policies, or employees.
            </p>

          </div>
        )}

        {/* Chat Messages */}

        <div className="space-y-8 mb-32">

          {messages.map((msg, index) => (
            <div key={index}
            id={`msg-${index}`}
            >

              {msg.agent && (
                <AgentBadge
                  agent={msg.agent}
                />
              )}

              <MessageBubble
                role={msg.role}
                content={msg.content}
              />

            </div>
          ))}

          {loading && (
            <div className="bg-zinc-900 border border-zinc-800 rounded-2xl p-5">

              <div className="animate-pulse text-zinc-400">
                🤖 SaathiOS is analyzing...
              </div>

            </div>
          )}

        </div>

      </div>

      {/* Fixed Input */}

      <div className="sticky bottom-0 border-t border-zinc-800 bg-zinc-950">

        <div className="max-w-5xl mx-auto p-4">

          <div className="flex gap-3">

            <input
              className="
                flex-1
                rounded-xl
                border
                border-zinc-800
                bg-zinc-900
                p-4
                text-white
                outline-none
                focus:border-blue-500
              "
              value={query}
              placeholder="Ask anything about HR..."
              onChange={(e) =>
                setQuery(e.target.value)
              }
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  sendMessage();
                }
              }}
            />

            <button
              className="
                px-6
                rounded-xl
                bg-blue-600
                hover:bg-blue-700
                text-white
                font-medium
              "
              onClick={() => sendMessage()}
            >
              Send
            </button>

          </div>

        </div>

      </div>

    </main>

    <ConversationNav
    messages={messages}
  />

  </div>
);
}