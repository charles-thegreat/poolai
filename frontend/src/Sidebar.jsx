import React, { useState, useMemo } from 'react';

/**
 * Sidebar
 * Props:
 *  - roles: Array<{ id: string, name: string, scope: "external"|"internal", icon?: ReactNode }>
 *  - onChange: (selectedIds: string[]) => void
 */
export default function Sidebar({
  roles,
  onChange,
}) {
  const defaultRoles = useMemo(
    () =>
      roles ?? [
        { id: 'ft_ext', name: 'Field Team', scope: 'external', icon: '👷' },
        { id: 'ft_int', name: 'Field Team', scope: 'internal', icon: '👷' },
        { id: 'tech', name: 'Sales/Tech Support', scope: 'internal', icon: '🛠️' },
        { id: 'train', name: 'Training', scope: 'internal', icon: '🎓' },
        { id: 'ops', name: 'Ops/Management', scope: 'internal', icon: '📊' },
      ],
    [roles]
  );

  const [selected, setSelected] = useState(() => new Set());

  const toggle = (id) => {
    const next = new Set(selected);
    if (next.has(id)) next.delete(id);
    else next.add(id);
    setSelected(next);
    onChange?.(Array.from(next));
  };

  const scopeBadge = (scope) => (
    <span className={`role-badge ${scope === 'external' ? 'badge-external' : 'badge-internal'}`}>
      {scope}
    </span>
  );

//   // simple inline icon (user-circle)
//   const Icon = ({ active }) => (
//     <svg
//       aria-hidden="true"
//       width="18"
//       height="18"
//       viewBox="0 0 24 24"
//       className={`role-icon ${active ? 'active' : ''}`}
//     >
//       <path d="M12 12c2.761 0 5-2.462 5-5.5S14.761 1 12 1 7 3.462 7 6.5 9.239 12 12 12zm0 2c-4.418 0-8 2.91-8 6.5 0 .276.224.5.5.5h15c.276 0 .5-.224.5-.5 0-3.59-3.582-6.5-8-6.5z"/>
//     </svg>
//   );

  return (
    <aside className="sidebar" aria-label="Sidebar">
      <div className="sidebar-section">
        <h2 className="sidebar-h1">Your role</h2>
        <ul className="role-list" role="listbox" aria-multiselectable="true">
          {defaultRoles.map((r) => {
            const isActive = selected.has(r.id);
            return (
              <li key={r.id}>
                <button
                  type="button"
                  className={`role-item ${isActive ? 'role-selected' : ''}`}
                  onClick={() => toggle(r.id)}
                  aria-pressed={isActive}
                  aria-label={`Toggle role ${r.name} ${r.scope}`}
                >
                <span className="role-icon" aria-hidden="true">{r.icon}</span>
                  <span className="role-name">{r.name}</span>
                  {scopeBadge(r.scope)}
                  <span className="role-check" aria-hidden="true">
                    {isActive ? '✓' : ''}
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      </div>

      <div className="sidebar-section">
        <h3 className="sidebar-subtitle">Recent chats</h3>
        <ul className="recent-list">
          <li>
            <button type="button" className="recent-item">
              Moisture mitigation Q&A
              <span className="recent-meta">Today • 12:07 PM</span>
            </button>
          </li>
          <li>
            <button type="button" className="recent-item">
              Warranty language lookup
              <span className="recent-meta">Yesterday • 4:33 PM</span>
            </button>
          </li>
          <li>
            <button type="button" className="recent-item">
              CS Primer vs Epoxy comparison
              <span className="recent-meta">Mon • 10:12 AM</span>
            </button>
          </li>
        </ul>
      </div>
    </aside>
  );
}
