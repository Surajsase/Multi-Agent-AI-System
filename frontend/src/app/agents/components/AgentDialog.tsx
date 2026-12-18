import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Bot, Code, Settings2 } from "lucide-react";

type AgentDialogProps = {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onSave: (agent: any) => void;
  editingAgent?: any | null;
  isLoading?: boolean;
};

export function AgentDialog({ open, onOpenChange, onSave, editingAgent, isLoading }: AgentDialogProps) {
  const [formData, setFormData] = useState({
    name: "",
    description: "",
    model_name: "gpt-4o",
    system_prompt: "You are a helpful assistant.",
    capabilities: "",
    memory_enabled: false,
    status: "active",
  });

  useEffect(() => {
    if (open) {
      if (editingAgent) {
        setFormData({
          name: editingAgent.name,
          description: editingAgent.description || "",
          model_name: editingAgent.model_name,
          system_prompt: editingAgent.system_prompt || "",
          capabilities: editingAgent.capabilities?.join(", ") || "",
          memory_enabled: editingAgent.memory_enabled || false,
          status: editingAgent.status || "active",
        });
      } else {
        setFormData({
          name: "",
          description: "",
          model_name: "gpt-4o",
          system_prompt: "You are a helpful assistant.",
          capabilities: "",
          memory_enabled: false,
          status: "active",
        });
      }
    }
  }, [open, editingAgent]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const payload = {
      ...formData,
      capabilities: formData.capabilities.split(",").map(s => s.trim()).filter(Boolean),
    };
    onSave(payload);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[500px] bg-black/95 border border-white/10 text-white shadow-2xl overflow-y-auto max-h-[90vh]">
        <form onSubmit={handleSubmit}>
          <DialogHeader>
            <DialogTitle className="text-xl flex items-center gap-2">
              <Bot className="w-5 h-5 text-primary" />
              {editingAgent ? "Edit Agent" : "Create New Agent"}
            </DialogTitle>
            <DialogDescription className="text-white/60">
              Configure your autonomous agent's capabilities and access parameters.
            </DialogDescription>
          </DialogHeader>
          <div className="grid gap-5 py-6">
            <div className="grid gap-2">
              <Label htmlFor="name">Agent Name</Label>
              <Input
                id="name"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                placeholder="e.g. CodeReviewerAgent"
                required
                className="bg-white/5 border-white/10"
              />
            </div>
            <div className="grid gap-2">
              <Label htmlFor="description">Description</Label>
              <Textarea
                id="description"
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                placeholder="What does this agent do?"
                className="bg-white/5 border-white/10 resize-none h-20"
              />
            </div>
            <div className="grid gap-2">
              <Label>Base Model</Label>
              <Select value={formData.model_name} onValueChange={(val) => setFormData({ ...formData, model_name: val || "gpt-4o" })}>
                <SelectTrigger className="bg-white/5 border-white/10">
                  <SelectValue placeholder="Select a model" />
                </SelectTrigger>
                <SelectContent className="bg-black/95 border-white/10 text-white">
                  <SelectItem value="gpt-4o">GPT-4o (OpenAI)</SelectItem>
                  <SelectItem value="claude-3-5-sonnet">Claude 3.5 Sonnet (Anthropic)</SelectItem>
                  <SelectItem value="llama-3-70b">Llama 3 70B (Groq)</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="grid gap-2">
              <Label htmlFor="capabilities">Tools & Capabilities (comma separated)</Label>
              <Input
                id="capabilities"
                value={formData.capabilities}
                onChange={(e) => setFormData({ ...formData, capabilities: e.target.value })}
                placeholder="e.g. web_search, code_execution, read_files"
                className="bg-white/5 border-white/10"
              />
            </div>
            
            <div className="flex items-center justify-between rounded-lg border border-white/10 bg-white/5 p-4">
              <div className="space-y-0.5">
                <Label className="text-sm">Memory Access</Label>
                <p className="text-xs text-white/50">Allow agent to read/write persistent vectors.</p>
              </div>
              <Switch
                checked={formData.memory_enabled}
                onCheckedChange={(checked) => setFormData({ ...formData, memory_enabled: checked })}
              />
            </div>

            <div className="grid gap-2">
              <Label>Status</Label>
              <Select value={formData.status} onValueChange={(val) => setFormData({ ...formData, status: val || "active" })}>
                <SelectTrigger className="bg-white/5 border-white/10">
                  <SelectValue placeholder="Select status" />
                </SelectTrigger>
                <SelectContent className="bg-black/95 border-white/10 text-white">
                  <SelectItem value="active">Active (Available)</SelectItem>
                  <SelectItem value="inactive">Inactive (Suspended)</SelectItem>
                  <SelectItem value="training">Training</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </div>
          <DialogFooter>
            <Button type="button" variant="ghost" onClick={() => onOpenChange(false)}>
              Cancel
            </Button>
            <Button type="submit" disabled={isLoading} className="bg-primary hover:bg-primary/80 text-white">
              {isLoading ? "Saving..." : editingAgent ? "Save Changes" : "Create Agent"}
            </Button>
          </DialogFooter>
        </form>
      </DialogContent>
    </Dialog>
  );
}
