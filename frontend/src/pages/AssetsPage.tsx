import { useState } from 'react'
import { AssetTree, type AssetNode } from '../components/asset-tree/AssetTree'
import { useAsset, useAssetTree } from '../hooks/useAssets'

function AssetDetail({ assetId }: { assetId: string }) {
  const { data, isLoading } = useAsset(assetId)
  const [tab, setTab] = useState<'master' | 'attrs' | 'docs' | 'bom'>('master')

  if (isLoading) return <p style={{ color: '#6b7280' }}>Cargando…</p>
  if (!data) return null

  const tabs = [
    { key: 'master', label: 'Datos Maestros' },
    { key: 'attrs', label: 'Atributos Técnicos' },
    { key: 'docs', label: 'Documentos' },
    { key: 'bom', label: 'BOM' },
  ] as const

  return (
    <div>
      <h2 style={{ marginBottom: 4 }}>{data.tag} — {data.name}</h2>
      <div style={{ display: 'flex', gap: 8, marginBottom: 16 }}>
        {tabs.map(t => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            style={{
              padding: '5px 14px',
              borderRadius: 4,
              border: '1px solid #e2e8f0',
              background: tab === t.key ? '#2563eb' : 'white',
              color: tab === t.key ? 'white' : '#374151',
              cursor: 'pointer',
              fontSize: 13,
            }}
          >
            {t.label}
          </button>
        ))}
      </div>

      {tab === 'master' && (
        <dl style={{ display: 'grid', gridTemplateColumns: '160px 1fr', gap: '6px 12px', fontSize: 13 }}>
          <dt style={{ color: '#6b7280' }}>Tag</dt><dd>{data.tag}</dd>
          <dt style={{ color: '#6b7280' }}>Nombre</dt><dd>{data.name}</dd>
          <dt style={{ color: '#6b7280' }}>Categoría</dt><dd>{data.category}</dd>
          <dt style={{ color: '#6b7280' }}>Nivel</dt><dd>{data.level}</dd>
          <dt style={{ color: '#6b7280' }}>Estado</dt><dd>{data.status}</dd>
          <dt style={{ color: '#6b7280' }}>Instalación</dt><dd>{data.install_date ?? '—'}</dd>
          <dt style={{ color: '#6b7280' }}>Garantía hasta</dt><dd>{data.warranty_expiry ?? '—'}</dd>
        </dl>
      )}
      {tab === 'attrs' && (
        <table style={{ width: '100%', fontSize: 13, borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid #e2e8f0' }}>
              <th style={{ textAlign: 'left', padding: '4px 8px', color: '#6b7280' }}>Atributo</th>
              <th style={{ textAlign: 'left', padding: '4px 8px', color: '#6b7280' }}>Valor</th>
            </tr>
          </thead>
          <tbody>
            {(data.dynamic_attributes ?? []).map((a: { name: string; value: string; unit?: string }) => (
              <tr key={a.name} style={{ borderBottom: '1px solid #f1f5f9' }}>
                <td style={{ padding: '4px 8px' }}>{a.name}</td>
                <td style={{ padding: '4px 8px' }}>{a.value} {a.unit}</td>
              </tr>
            ))}
            {!(data.dynamic_attributes?.length) && (
              <tr><td colSpan={2} style={{ padding: '12px 8px', color: '#9ca3af' }}>Sin atributos configurados.</td></tr>
            )}
          </tbody>
        </table>
      )}
      {tab === 'docs' && (
        <ul style={{ listStyle: 'none', padding: 0, fontSize: 13 }}>
          {(data.documents ?? []).map((d: { id: string; name: string; content_type: string }) => (
            <li key={d.id} style={{ marginBottom: 6 }}>
              <a href={`/api/v1/assets/${data.id}/documents/${d.id}/download`} target="_blank" rel="noreferrer">
                📄 {d.name}
              </a>
            </li>
          ))}
          {!(data.documents?.length) && <li style={{ color: '#9ca3af' }}>Sin documentos adjuntos.</li>}
        </ul>
      )}
      {tab === 'bom' && (
        <table style={{ width: '100%', fontSize: 13, borderCollapse: 'collapse' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid #e2e8f0' }}>
              <th style={{ textAlign: 'left', padding: '4px 8px', color: '#6b7280' }}>N° Parte</th>
              <th style={{ textAlign: 'left', padding: '4px 8px', color: '#6b7280' }}>Nombre</th>
              <th style={{ textAlign: 'left', padding: '4px 8px', color: '#6b7280' }}>Cantidad</th>
            </tr>
          </thead>
          <tbody>
            {(data.bom ?? []).map((b: { repuesto_id: string; part_number: string; name: string; quantity: number; unit: string }) => (
              <tr key={b.repuesto_id} style={{ borderBottom: '1px solid #f1f5f9' }}>
                <td style={{ padding: '4px 8px' }}>{b.part_number}</td>
                <td style={{ padding: '4px 8px' }}>{b.name}</td>
                <td style={{ padding: '4px 8px' }}>{b.quantity} {b.unit}</td>
              </tr>
            ))}
            {!(data.bom?.length) && (
              <tr><td colSpan={3} style={{ padding: '12px 8px', color: '#9ca3af' }}>Sin ítems en BOM.</td></tr>
            )}
          </tbody>
        </table>
      )}
    </div>
  )
}

export function AssetsPage() {
  const { data: tree = [], isLoading } = useAssetTree()
  const [selectedAsset, setSelectedAsset] = useState<AssetNode | null>(null)

  return (
    <div style={{ display: 'flex', gap: 24, height: '100%' }}>
      {/* Left panel — asset tree */}
      <div
        style={{
          width: 300,
          flexShrink: 0,
          background: 'white',
          borderRadius: 8,
          padding: 16,
          boxShadow: '0 1px 4px rgba(0,0,0,0.06)',
          overflowY: 'auto',
        }}
      >
        <h3 style={{ margin: '0 0 12px', fontSize: 15 }}>Árbol de Activos</h3>
        {isLoading ? (
          <p style={{ color: '#9ca3af', fontSize: 13 }}>Cargando…</p>
        ) : (
          <AssetTree
            nodes={tree}
            selectedId={selectedAsset?.id}
            onSelect={setSelectedAsset}
          />
        )}
      </div>

      {/* Right panel — asset detail */}
      <div
        style={{
          flex: 1,
          background: 'white',
          borderRadius: 8,
          padding: 24,
          boxShadow: '0 1px 4px rgba(0,0,0,0.06)',
          overflowY: 'auto',
        }}
      >
        {selectedAsset ? (
          <AssetDetail assetId={selectedAsset.id} />
        ) : (
          <p style={{ color: '#9ca3af', marginTop: 24 }}>
            Selecciona un activo del árbol para ver su detalle.
          </p>
        )}
      </div>
    </div>
  )
}
