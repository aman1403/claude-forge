/**
 * Claude Forge — framework constants.
 *
 * SANDBOX_CLIENTS and QUICK_ACTIONS are placeholder defaults.
 * In production, the frontend reads these from GET /config
 * which is driven by your FrameworkConfig.
 */

export const THINKING_PHRASES = [
  "thinking",
  "reasoning",
  "analyzing",
  "searching",
  "connecting the dots",
  "reviewing data",
  "pulling insights",
  "cross-referencing",
  "running numbers",
  "digging deeper",
  "evaluating",
  "synthesizing",
  "considering options",
  "checking sources",
  "crunching data",
];

/**
 * Placeholder clients — override via GET /config sidebar_tabs.
 */
export const SANDBOX_CLIENTS: { ref: string; name: string }[] = [];

/**
 * Default quick actions — override via GET /config quick_actions.
 */
export const QUICK_ACTIONS = [
  {
    title: "What can you do?",
    description: "Learn about available capabilities",
    prompt: "What tools and capabilities do you have?",
    icon: "search",
  },
  {
    title: "Create a Skill",
    description: "Define a reusable workflow",
    prompt: "Help me create a new skill",
    icon: "star",
  },
];
