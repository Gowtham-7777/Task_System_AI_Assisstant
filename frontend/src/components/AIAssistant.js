import React, { useState, useRef, useEffect } from "react";
import { taskAPI } from "../api";
import "./AIAssistant.css";

function AIAssistant({ onCommandExecuted }) {
  const [messages, setMessages] = useState([
    {
      type: "assistant",
      text: 'Hello! 👋 I can help you manage tasks. Try commands like:\n• "Add task to prepare presentation"\n• "Start working on presentation"\n• "Mark presentation as completed"\n• "Show all in progress tasks"',
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSendCommand = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = input;
    setInput("");
    setMessages((prev) => [...prev, { type: "user", text: userMessage }]);
    setLoading(true);

    try {
      const response = await taskAPI.executeAICommand(userMessage);
      const result = response.data;

      let responseText = result.message || "Command executed";
      if (result.tasks && result.tasks.length > 0) {
        responseText +=
          "\n\n" +
          result.tasks.map((t) => `• ${t.title} (${t.state})`).join("\n");
      }

      setMessages((prev) => [
        ...prev,
        {
          type: "assistant",
          text: responseText,
          success: result.success,
        },
      ]);

      if (result.success) {
        onCommandExecuted();
      }
    } catch (error) {
      const errorMessage =
        error.response?.data?.message || "Failed to process command";
      setMessages((prev) => [
        ...prev,
        {
          type: "assistant",
          text: "❌ " + errorMessage,
          success: false,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="ai-assistant">
      <div className="ai-header">
        <h3>🤖 AI Assistant</h3>
      </div>

      <div className="ai-messages">
        {messages.map((msg, idx) => (
          <div key={idx} className={`message message-${msg.type}`}>
            <div className="message-content">
              {msg.text.split("\n").map((line, i) => (
                <React.Fragment key={i}>
                  {line}
                  {i < msg.text.split("\n").length - 1 && <br />}
                </React.Fragment>
              ))}
            </div>
          </div>
        ))}
        {loading && (
          <div className="message message-assistant">
            <div className="message-content loading-dots">
              <span></span>
              <span></span>
              <span></span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSendCommand} className="ai-input-form">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type a command..."
          disabled={loading}
          maxLength="200"
        />
        <button type="submit" disabled={loading || !input.trim()}>
          Send
        </button>
      </form>
    </div>
  );
}

export default AIAssistant;
