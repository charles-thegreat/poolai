import React from 'react';

const DEFAULT_ACTIONS = [
  {
    title: "Spec Sheet",
    text: "Pull the warranty clause for cold-weather applications.",
    icon: "📄",
  },
  {
    title: "Product Data",
    text: "What are the temp ranges for winter-grade hardener?",
    icon: "🌡️",
  },
  {
    title: "Coverage Rates",
    text: "Coverage rate for 1500 sqft at 30 mils?",
    icon: "⏰", 
  },
  {
    title: "SKU Lookup",
    text: "What SKU for winter-grade hardener?",
    icon: "🔍",
  },
];

/**
 * QuickActions
 * Props:
 *   onPick: (text: string, action?: {title, text}) => void   // called when a card is clicked
 *   actions: Array<{title: string, text: string}>             // optional override list
 *   sendOnClick: boolean                                      // if true, component asks parent to send immediately
 */
export default function QuickActions({ onPick, actions = DEFAULT_ACTIONS, sendOnClick = false }) {
  const handleClick = (a) => {
    if (typeof onPick === 'function') onPick(a.text, a, { send: sendOnClick });
  };

  return (
    <div className="quick-actions" role="region" aria-label="Quick actions">
      <div className="quick-actions-title">Quick Actions</div>
      <div className="quick-actions-grid">
        {actions.map((a, i) => (
          <button
            key={i}
            type="button"
            className="quick-card"
            onClick={() => handleClick(a)}
            aria-label={`Use quick action: ${a.title}`}
          >
            <div className="quick-card-icon" aria-hidden="true">{a.icon}</div>
            <div className="quick-card-title">{a.title}</div>
            <div className="quick-card-text">{a.text}</div>
          </button>
        ))}
      </div>
    </div>
  );
}
