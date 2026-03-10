import { useState } from 'react'

export interface AssetNode {
  id: string
  tag: string
  name: string
  level: string
  status: string
  children?: AssetNode[]
}

interface AssetTreeProps {
  nodes: AssetNode[]
  selectedId?: string
  onSelect: (asset: AssetNode) => void
}

function TreeNode({ node, depth, selectedId, onSelect }: {
  node: AssetNode
  depth: number
  selectedId?: string
  onSelect: (a: AssetNode) => void
}) {
  const [open, setOpen] = useState(depth < 2)
  const hasChildren = node.children && node.children.length > 0
  const isSelected = node.id === selectedId

  return (
    <div>
      <div
        onClick={() => { onSelect(node); if (hasChildren) setOpen(o => !o) }}
        style={{
          display: 'flex',
          alignItems: 'center',
          padding: '5px 8px',
          paddingLeft: `${8 + depth * 16}px`,
          cursor: 'pointer',
          background: isSelected ? '#dbeafe' : 'transparent',
          borderRadius: 4,
          marginBottom: 1,
        }}
      >
        {hasChildren && (
          <span style={{ marginRight: 6, fontSize: 10, color: '#64748b' }}>
            {open ? '▼' : '▶'}
          </span>
        )}
        {!hasChildren && <span style={{ marginRight: 6, width: 16 }} />}
        <span style={{ fontSize: 13, flex: 1 }}>
          <strong style={{ color: '#374151' }}>{node.tag}</strong>{' '}
          <span style={{ color: '#6b7280' }}>{node.name}</span>
        </span>
        <span
          style={{
            fontSize: 11,
            padding: '1px 6px',
            borderRadius: 10,
            background: node.status === 'Activo' ? '#dcfce7' : '#fee2e2',
            color: node.status === 'Activo' ? '#166534' : '#991b1b',
          }}
        >
          {node.status}
        </span>
      </div>
      {open && hasChildren && node.children!.map(child => (
        <TreeNode key={child.id} node={child} depth={depth + 1} selectedId={selectedId} onSelect={onSelect} />
      ))}
    </div>
  )
}

export function AssetTree({ nodes, selectedId, onSelect }: AssetTreeProps) {
  return (
    <div style={{ fontFamily: 'system-ui, sans-serif' }}>
      {nodes.length === 0 && (
        <p style={{ color: '#9ca3af', fontSize: 13, padding: '12px 8px' }}>
          No hay activos registrados.
        </p>
      )}
      {nodes.map(node => (
        <TreeNode key={node.id} node={node} depth={0} selectedId={selectedId} onSelect={onSelect} />
      ))}
    </div>
  )
}
