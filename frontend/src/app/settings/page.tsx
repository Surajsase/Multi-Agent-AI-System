"use client";

import { Settings, Save } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function SettingsPage() {
  return (
    <div className="p-8 max-w-5xl mx-auto">
      <header className="flex justify-between items-center mb-8">
        <div>
          <h2 className="text-3xl font-bold flex items-center space-x-2">
            <Settings className="text-primary w-8 h-8" />
            <span>Platform Settings</span>
          </h2>
          <p className="text-muted-foreground mt-1">Configure global platform behavior and integrations.</p>
        </div>
        <Button className="bg-primary hover:bg-primary/80 text-white">
          <Save className="w-4 h-4 mr-2" />
          Save Changes
        </Button>
      </header>

      <Tabs defaultValue="providers" className="w-full">
        <TabsList className="grid w-full grid-cols-3 bg-black/40 border border-white/10 glass-panel mb-8 h-12">
          <TabsTrigger value="providers" className="data-[state=active]:bg-primary/20 data-[state=active]:text-primary">LLM Providers</TabsTrigger>
          <TabsTrigger value="sso" className="data-[state=active]:bg-primary/20 data-[state=active]:text-primary">SSO & Auth</TabsTrigger>
          <TabsTrigger value="kafka" className="data-[state=active]:bg-primary/20 data-[state=active]:text-primary">Event Bus</TabsTrigger>
        </TabsList>
        
        <TabsContent value="providers">
          <Card className="glass-panel border-white/10 shadow-xl">
            <CardHeader>
              <CardTitle>LLM API Keys</CardTitle>
              <CardDescription>Configure credentials for the foundational models powering your agents.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-2">
                <Label htmlFor="openai">OpenAI API Key</Label>
                <Input id="openai" type="password" defaultValue="sk-..." className="bg-black/40 border-white/10" />
              </div>
              <div className="space-y-2">
                <Label htmlFor="anthropic">Anthropic API Key</Label>
                <Input id="anthropic" type="password" defaultValue="sk-ant-..." className="bg-black/40 border-white/10" />
              </div>
              <div className="space-y-2">
                <Label htmlFor="groq">Groq API Key (Fast Inference)</Label>
                <Input id="groq" type="password" defaultValue="gsk_..." className="bg-black/40 border-white/10" />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="sso">
          <Card className="glass-panel border-white/10 shadow-xl">
            <CardHeader>
              <CardTitle>Keycloak SSO Integration</CardTitle>
              <CardDescription>Enterprise Single Sign-On parameters for RBAC.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-2">
                <Label htmlFor="issuer">OpenID Issuer URL</Label>
                <Input id="issuer" type="url" defaultValue="http://localhost:8080/realms/enterprise-ai" className="bg-black/40 border-white/10" />
              </div>
              <div className="space-y-2">
                <Label htmlFor="client_id">Client ID</Label>
                <Input id="client_id" type="text" defaultValue="nexus-frontend" className="bg-black/40 border-white/10" />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="kafka">
          <Card className="glass-panel border-white/10 shadow-xl">
            <CardHeader>
              <CardTitle>Kafka Configuration</CardTitle>
              <CardDescription>Parameters for the asynchronous workflow event bus.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="space-y-2">
                <Label htmlFor="broker">Bootstrap Servers</Label>
                <Input id="broker" type="text" defaultValue="localhost:9092" className="bg-black/40 border-white/10" />
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
