import React, { useEffect } from 'react';
import ReactFlow, { Background, Controls, MiniMap, useNodesState, useEdgesState, Node } from 'reactflow';
import 'reactflow/dist/style.css';
import CustomNode from '../../../components/CustomNode';

const nodeTypes = {
  orchestrator: CustomNode,
  research: CustomNode,
  writer: CustomNode,
  coder: CustomNode,
  analyst: CustomNode,
  aggregator: CustomNode
};

export default function ExecutionGraph({ workflowDef, activePhase }: { workflowDef: { nodes: any[], edges: any[] }, activePhase: string | null }) {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);

  useEffect(() => {
    if (workflowDef.nodes && workflowDef.nodes.length > 0) {
      setNodes(workflowDef.nodes.map(node => ({
        ...node,
        // Make them unselectable/undraggable in monitor mode
        draggable: false,
        selectable: false
      })));
      setEdges(workflowDef.edges);
    }
  }, [workflowDef, setNodes, setEdges]);

  // Highlight active node (Simplified: we assume orchestrator is active in our simulated worker)
  useEffect(() => {
    setNodes((nds) => 
      nds.map(node => {
        // In a full implementation, you'd match node.id to the log's agent_id.
        // For our simulated worker.py which uses OrchestratorAgent, we'll highlight orchestrators.
        const isActive = activePhase && node.type === 'orchestrator';
        return {
          ...node,
          style: {
            ...node.style,
            boxShadow: isActive ? '0 0 20px rgba(80, 37, 208, 0.8)' : 'none',
            border: isActive ? '2px solid var(--color-primary)' : undefined,
            transition: 'all 0.3s ease'
          }
        };
      })
    );
  }, [activePhase, setNodes]);

  return (
    <ReactFlow
      nodes={nodes}
      edges={edges}
      onNodesChange={onNodesChange}
      onEdgesChange={onEdgesChange}
      nodeTypes={nodeTypes}
      fitView
      className="bg-transparent"
      zoomOnScroll={false}
      panOnDrag={true}
    >
      <Background color="#ffffff" gap={24} size={1} style={{ opacity: 0.03 }} />
      <Controls showInteractive={false} />
    </ReactFlow>
  );
}
