"use client";

import { useState } from "react";
import { useChatSession } from "./lib/hooks/useChatSession";
import { getSessionId } from "./lib/transport";
import { Sidebar } from "./components/Sidebar";
import ChatHeader from "./components/ChatHeader";
import WelcomeScreen from "./components/WelcomeScreen";
import MessageList from "./components/MessageList";
import InputBar from "./components/InputBar";
import DeckPanel from "./components/DeckPanel";
import FeedbackModal from "./components/FeedbackModal";

export default function Chat() {
  const session = useChatSession();
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const isWelcome =
    session.historyMessages.length === 0 && session.messages.length === 0;

  return (
    <div
      className="flex h-screen font-sans"
      style={{ background: "var(--bspk-bg)" }}
    >
      {isSidebarOpen && (
        <button
          type="button"
          aria-label="Close sidebar"
          onClick={() => setIsSidebarOpen(false)}
          className="fixed inset-0 z-20 bg-black/40 md:hidden"
        />
      )}

      <div
        className={`fixed inset-y-0 left-0 z-30 shrink-0 transition-transform duration-200 md:static md:translate-x-0 ${
          isSidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <Sidebar
          activeTab={session.sideTab}
          onTabChange={session.handleTabChange}
          onNewChat={() => {
            session.startNewChat();
            setIsSidebarOpen(false);
          }}
          sessions={session.sessions}
          activeSessionId={getSessionId()}
          loadingSession={session.loadingSession}
          onLoadSession={(sid) => {
            session.loadSession(sid);
            setIsSidebarOpen(false);
          }}
          onDeleteSession={session.deleteSession}
          onSelectClient={(name) => {
            session.handleSendMessage(`Tell me about ${name}`);
            setIsSidebarOpen(false);
          }}
          skills={session.skills}
          onSelectSkill={(name) => {
            session.handleSendMessage(`Run the ${name} skill`);
            setIsSidebarOpen(false);
          }}
          scheduledAgents={session.scheduledAgents}
          expandedAgent={session.expandedAgent}
          agentRuns={session.agentRuns}
          triggeringAgent={session.triggeringAgent}
          onExpandAgent={(id) => {
            session.setExpandedAgent(id);
            if (id) session.fetchAgentRuns(id);
          }}
          onToggleAgent={session.toggleAgent}
          onRunAgent={session.runAgentNow}
          onDeleteAgent={session.deleteAgent}
          onLoadRunResult={(runId, agentName) => {
            session.loadRunResult(runId, agentName);
            setIsSidebarOpen(false);
          }}
          integrations={session.integrations}
          customTools={session.customTools}
          onSelectTool={(name) => {
            session.handleSendMessage(`Run the custom tool "${name}"`);
            setIsSidebarOpen(false);
          }}
          isActive={session.isActive}
        />
      </div>

      {/* Main content area */}
      <div className="flex min-w-0 flex-1 flex-col overflow-hidden">
        <ChatHeader
          sessionTitle={session.sessionTitle}
          onOpenSidebar={() => setIsSidebarOpen(true)}
        />

        <div className="flex min-w-0 flex-1 overflow-hidden">
          {/* Chat column */}
          <div className="flex min-w-0 flex-1 flex-col">
            {isWelcome ? (
              <>
                <WelcomeScreen
                  onSendMessage={session.handleSendMessage}
                  isActive={session.isActive}
                />
                <InputBar
                  input={session.input}
                  onInputChange={session.setInput}
                  onSubmit={session.handleSubmit}
                  onStop={session.handleStop}
                  isActive={session.isActive}
                  files={session.files}
                  onFilesChange={session.setFiles}
                />
              </>
            ) : (
              <>
                <MessageList
                  historyMessages={session.historyMessages}
                  messages={session.messages}
                  status={session.status}
                  error={session.error ?? null}
                  isActive={session.isActive}
                  feedbackGiven={session.feedbackGiven}
                  onThumbUp={(id) => session.submitFeedback(id, "up")}
                  onThumbDown={(id) => session.setFeedbackModal({ messageId: id })}
                  taskProgress={session.taskProgress}
                />
                <InputBar
                  input={session.input}
                  onInputChange={session.setInput}
                  onSubmit={session.handleSubmit}
                  onStop={session.handleStop}
                  isActive={session.isActive}
                  files={session.files}
                  onFilesChange={session.setFiles}
                />
              </>
            )}
          </div>

          {/* Deck side panel */}
          {session.deckHtml && (
            <DeckPanel
              html={session.deckHtml}
              onClose={() => session.setDeckHtml(null)}
            />
          )}
        </div>
      </div>

      {/* Feedback modal */}
      {session.feedbackModal && (
        <FeedbackModal
          messageId={session.feedbackModal.messageId}
          onSubmit={(messageId, comment) => {
            session.submitFeedback(messageId, "down", comment);
          }}
          onCancel={() => session.setFeedbackModal(null)}
        />
      )}
    </div>
  );
}
